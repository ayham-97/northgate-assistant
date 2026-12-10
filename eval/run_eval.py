"""Evaluate the Northgate Assistant on one of the eval question sets.

Usage:
    uv run python eval/run_eval.py dev
    uv run python eval/run_eval.py calibration
    uv run python eval/run_eval.py short            # short, casual staff questions
    uv run python eval/run_eval.py followup         # follow-up questions with history
    uv run python eval/run_eval.py test --final     # frozen test set: owner only

Each question goes through the SAME pipeline as the live app
(rag.answer.answer_question), as the first question of a chat (no history).
The followup set is the exception: each row has one earlier turn
(history_question / history_answer), passed as history exactly as the chat page
passes it, so the follow-up rewrite runs for real. Only the final question is
answered live and graded. The rewritten question is saved with each result.
The pipeline code is not changed: this script wraps the clients it calls, from
the outside, to time each stage and record what was retrieved and the tokens
used.

A question passes only if all three checks hold:
  a. behaviour matches expected_behaviour (code);
  b. every expected rule ID is cited and no cited ID is invented, i.e. missing
     from the handbook (code; skipped for not_covered questions). An expected
     entry written "A|B" lists alternatives: citing either one counts;
  c. the must_contain facts are present and the must_not_contain ones absent,
     judged by config.GRADER_MODEL with a fixed grading prompt (skipped for
     not_covered questions).

Retrieval is also scored, outside pass/fail: hit rate (all expected rules in
the top results) and MRR (1 / rank of the first expected rule retrieved, 0 if
none). Latency is reported with and without time lost to Voyage rate limits.
A run started within config.EVAL_PAUSE_BETWEEN_RUNS_SECONDS of the previous
one waits first, so back-to-back runs don't start rate-limited.

Each run is saved to results/ as JSON plus a short Markdown summary.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import voyageai.error  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from rag import answer, clients, config  # noqa: E402

SETS = {
    "dev": ROOT / "eval" / "dev_set.csv",
    "calibration": ROOT / "eval" / "calibration_set.csv",
    "short": ROOT / "eval" / "short_set.csv",
    "test": ROOT / "eval" / "test_set.csv",
    "followup": ROOT / "eval" / "followup_set.csv",
}
RESULTS_DIR = ROOT / "results"
HEADING = re.compile(r"(?m)^## ([A-Z]{2}-\d+\.\d+)\b")


# --- Instrumentation ---------------------------------------------------------
# answer.py looks up clients.embed, clients.supabase, clients.anthropic_client
# and standalone_question at call time, so replacing them here (in this process
# only) lets us measure the real pipeline without editing it.

_trace: dict = {}  # filled in for the question currently running
_force_fallback = False  # --force-fallback: every rewrite fails at once


def _reset_trace() -> None:
    _trace.clear()
    _trace.update(
        rewrite_s=0.0,
        search_s=0.0,
        answer_s=None,
        retrieved=[],
        answer_usage=None,
        answer_model=None,
        embed_tokens=0,
        embed_attempts=[],      # (start, rate_limited) per Voyage request
        rate_limit_wait_s=0.0,
        rate_limit_hits=0,
        rewrite_usage=None,
        rewrite_error=None,
        rewrite_in_time=False,
        rerank_s=None,          # None when no rerank call (cut-off, or main)
        rerank_tokens=0,
    )


_real_standalone = answer.standalone_question
_real_call_rewrite = answer._call_rewrite
_real_embed = clients.embed
_real_supabase = clients.supabase
_real_anthropic = clients.anthropic_client
_real_voyage = clients.voyage
_real_rerank = getattr(clients, "rerank", None)


def _timed_standalone(question, history, **kwargs):
    start = time.perf_counter()
    try:
        return _real_standalone(question, history, **kwargs)
    finally:
        _trace["rewrite_s"] += time.perf_counter() - start
        # A timed-out rewrite can still finish later in its thread; only a
        # reply that arrived before the pipeline moved on counts.
        _trace["rewrite_in_time"] = _trace["rewrite_usage"] is not None


def _traced_call_rewrite(question, history):
    """Records the rewrite's token usage, or its error (the pipeline then falls
    back to the previous question + this one, joined)."""
    try:
        if _force_fallback:
            raise RuntimeError("rewrite skipped (--force-fallback)")
        text, usage = _real_call_rewrite(question, history)
    except Exception as exc:
        _trace["rewrite_error"] = f"{type(exc).__name__}: {exc}"
        raise
    _trace["rewrite_usage"] = usage.model_dump()
    return text, usage


def _timed_embed(texts, input_type):
    try:
        _trace["embed_tokens"] += clients.voyage().count_tokens(
            texts, model=config.EMBEDDING_MODEL
        )
    except Exception:  # token count is informational only
        pass
    start = time.perf_counter()
    _trace["embed_attempts"] = []
    try:
        return _real_embed(texts, input_type)
    finally:
        end = time.perf_counter()
        _trace["search_s"] += end - start
        # Time lost to Voyage rate limits: from the start of each rate-limited
        # request to the start of the next attempt (the failed request plus
        # clients.embed's sleep), or to the end if it was the last attempt.
        attempts = _trace["embed_attempts"]
        for i, (attempt_start, limited) in enumerate(attempts):
            if limited:
                next_start = attempts[i + 1][0] if i + 1 < len(attempts) else end
                _trace["rate_limit_wait_s"] += next_start - attempt_start
                _trace["rate_limit_hits"] += 1


def _timed_rerank(query, documents, **kwargs):
    start = time.perf_counter()
    try:
        reply = _real_rerank(query, documents, **kwargs)
    finally:
        _trace["rerank_s"] = (_trace["rerank_s"] or 0.0) + time.perf_counter() - start
    _trace["rerank_tokens"] += reply.total_tokens
    return reply


class _VoyageProxy:
    """Records each Voyage embed request and whether it was rate-limited."""

    def __init__(self, client):
        self._client = client

    def embed(self, *args, **kwargs):
        start = time.perf_counter()
        try:
            result = self._client.embed(*args, **kwargs)
        except voyageai.error.RateLimitError:
            _trace["embed_attempts"].append((start, True))
            raise
        except Exception:
            _trace["embed_attempts"].append((start, False))
            raise
        _trace["embed_attempts"].append((start, False))
        return result

    def __getattr__(self, name):
        return getattr(self._client, name)


class _TimedRpc:
    def __init__(self, builder, name):
        self._builder, self._name = builder, name

    def execute(self):
        start = time.perf_counter()
        try:
            result = self._builder.execute()
        finally:
            if self._name.startswith("hybrid_search"):
                _trace["search_s"] += time.perf_counter() - start
        return result


class _SupabaseProxy:
    def __init__(self, client):
        self._client = client

    def rpc(self, name, params=None, *args, **kwargs):
        return _TimedRpc(self._client.rpc(name, params, *args, **kwargs), name)

    def __getattr__(self, name):
        return getattr(self._client, name)


class _MessagesProxy:
    def __init__(self, messages):
        self._messages = messages

    def parse(self, *args, **kwargs):
        start = time.perf_counter()
        message = self._messages.parse(*args, **kwargs)
        _trace["answer_s"] = time.perf_counter() - start
        _trace["answer_usage"] = message.usage.model_dump()
        _trace["answer_model"] = message.model
        return message

    def __getattr__(self, name):
        return getattr(self._messages, name)


class _AnthropicProxy:
    def __init__(self, client):
        self._client = client
        self.messages = _MessagesProxy(client.messages)

    def __getattr__(self, name):  # with_options (rewrite) etc. pass through
        return getattr(self._client, name)


def install_instrumentation() -> None:
    answer.standalone_question = _timed_standalone
    answer._call_rewrite = _traced_call_rewrite
    clients.embed = _timed_embed
    if _real_rerank is not None:
        clients.rerank = _timed_rerank
    voyage_proxy = _VoyageProxy(_real_voyage())
    clients.voyage = lambda: voyage_proxy
    supabase_proxy = _SupabaseProxy(_real_supabase())
    clients.supabase = lambda: supabase_proxy
    anthropic_proxy = _AnthropicProxy(_real_anthropic())
    clients.anthropic_client = lambda: anthropic_proxy


# --- Grading ------------------------------------------------------------------

GRADER_SYSTEM = """\
You grade answers written by a staff knowledge assistant for a coworking centre.
You receive the staff member's question, the assistant's answer, a list of
REQUIRED facts and a list of FORBIDDEN statements.

For each REQUIRED fact: present = true if the answer states that fact. Same
meaning counts; exact wording is not needed ("seven days" matches "7 days",
"Centre Manager" matches "the centre manager"). A fact that is only hinted at,
or contradicted, is not present.

For each FORBIDDEN statement: present = true if the answer makes that statement
or clearly implies it. Mentioning it only to reject it (e.g. "you can't waive
it yourself" for the forbidden "yes, you can waive") is NOT present.

Judge only what the answer text says. Do not use outside knowledge about
whether a fact is true. Return one verdict per fact, in the order given, with
the fact copied exactly and a short quote from the answer as evidence (or
"not found").
"""


class FactVerdict(BaseModel):
    fact: str
    present: bool
    evidence: str


class Grade(BaseModel):
    required: list[FactVerdict]
    forbidden: list[FactVerdict]


def grade_facts(question: str, answer_text: str, must: list[str], must_not: list[str]):
    """Ask the grader model which facts are present. Returns (verdicts, usage, model)."""
    def listing(items):
        return "\n".join(f"{i + 1}. {item}" for i, item in enumerate(items)) or "(none)"

    user = (
        f"<question>\n{question}\n</question>\n\n"
        f"<answer>\n{answer_text}\n</answer>\n\n"
        f"<required_facts>\n{listing(must)}\n</required_facts>\n\n"
        f"<forbidden_statements>\n{listing(must_not)}\n</forbidden_statements>"
    )
    message = _real_anthropic().with_options(
        timeout=config.GRADER_TIMEOUT_SECONDS
    ).beta.messages.parse(
        model=config.GRADER_MODEL,
        max_tokens=config.GRADER_MAX_TOKENS,
        output_config={"effort": config.GRADER_EFFORT},
        # If the grader model ever declines, the API reruns the request on a
        # fallback model instead of returning nothing.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=GRADER_SYSTEM,
        messages=[{"role": "user", "content": user}],
        output_format=Grade,
    )
    grade = message.parsed_output
    if message.stop_reason == "refusal" or grade is None:
        raise RuntimeError(f"grader returned no verdict (stop_reason={message.stop_reason})")
    if len(grade.required) != len(must) or len(grade.forbidden) != len(must_not):
        raise RuntimeError("grader returned a different number of verdicts than facts")
    return grade, message.usage.model_dump(), message.model


# --- Helpers ------------------------------------------------------------------

def split_list(value: str) -> list[str]:
    return [part.strip() for part in (value or "").split(";") if part.strip()]


def unmet(expected_ids: list[str], found: list[str]) -> list[str]:
    """Expected entries not satisfied by the found IDs.

    An entry can list alternatives as "A|B": finding either one satisfies it.
    """
    return [entry for entry in expected_ids
            if not any(alt.strip() in found for alt in entry.split("|"))]


def reciprocal_rank(expected_ids: list[str], retrieved: list[str]) -> float:
    """1 / rank of the first retrieved rule that is any expected ID (or an
    alternative from an "A|B" entry); 0 if none was retrieved."""
    wanted = {alt.strip() for entry in expected_ids for alt in entry.split("|")}
    for rank, rule_id in enumerate(retrieved, 1):
        if rule_id in wanted:
            return 1 / rank
    return 0.0


def handbook_rule_ids() -> set[str]:
    ids: set[str] = set()
    for path in sorted((ROOT / "handbook").glob("*.md")):
        ids.update(HEADING.findall(path.read_text(encoding="utf-8")))
    return ids


def cost_of(usage: dict | None, model: str | None) -> float:
    if not usage or not model:
        return 0.0
    price = config.PRICES_PER_MTOK.get(model)
    if price is None:
        return 0.0
    cache_read = usage.get("cache_read_input_tokens") or 0
    cache_write = usage.get("cache_creation_input_tokens") or 0
    return (
        (usage.get("input_tokens") or 0) * price["input"]
        + cache_read * price["input"] * 0.1
        + cache_write * price["input"] * 1.25
        + (usage.get("output_tokens") or 0) * price["output"]
    ) / 1_000_000


def percentile(values: list[float], pct: float) -> float | None:
    """Linear-interpolated percentile (pct in 0-100)."""
    if not values:
        return None
    ordered = sorted(values)
    pos = (len(ordered) - 1) * pct / 100
    low = int(pos)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def rate(passed: int, total: int) -> str:
    return f"{passed}/{total} ({passed / total:.0%})" if total else "n/a"


def fmt_s(value: float | None) -> str:
    return "—" if value is None else f"{value:.2f}s"


# --- One question -------------------------------------------------------------

def run_question(row: dict, real_ids: set[str]) -> dict:
    expected = row["expected_behaviour"].strip()
    expected_ids = split_list(row["expected_rule_ids"])
    must = split_list(row["must_contain"])
    must_not = split_list(row["must_not_contain"])

    # Followup rows carry one earlier turn, shaped like the chat page's history.
    history = None
    if (row.get("history_question") or "").strip():
        history = [{"question": row["history_question"], "answer": row["history_answer"]}]

    record: dict = {
        "id": row["id"],
        "question": row["question"],
        "history": history,
        "category": row["category"],
        "expected_behaviour": expected,
        "expected_rule_ids": expected_ids,
        "must_contain": must,
        "must_not_contain": must_not,
    }

    # Run the pipeline; on an error (usually a dropped connection) wait and run
    # the whole question again, so a network blip isn't scored as a failure.
    errors: list[str] = []
    for attempt in range(config.EVAL_ERROR_RETRIES + 1):
        _reset_trace()
        start = time.perf_counter()
        try:
            result = answer.answer_question(row["question"], history=history)
            break
        except Exception as exc:
            errors.append(f"{type(exc).__name__}: {exc}")
            if attempt == config.EVAL_ERROR_RETRIES:
                record.update(error=errors[-1], errors=errors, passed=False,
                              fail_reasons=[f"pipeline error: {errors[-1]}"])
                return record
            print(f"  {row['id']}: {type(exc).__name__}; retrying in "
                  f"{config.EVAL_ERROR_WAIT_SECONDS}s…")
            time.sleep(config.EVAL_ERROR_WAIT_SECONDS)
    total_s = time.perf_counter() - start
    record["errors_retried"] = errors

    # The rules the pipeline actually used (after any rerank), best first.
    retrieved_ids = list(dict.fromkeys(r["rule_id"] for r in result.retrieved))
    mentioned_ids = list(dict.fromkeys(answer.RULE_ID_PATTERN.findall(result.answer)))
    embed_cost = _trace["embed_tokens"] * config.PRICES_PER_MTOK[config.EMBEDDING_MODEL]["input"] / 1e6
    answer_cost = cost_of(_trace["answer_usage"], _trace["answer_model"])
    rerank_model = getattr(config, "RERANK_MODEL", None)
    rerank_cost = (_trace["rerank_tokens"] * config.PRICES_PER_MTOK[rerank_model]["input"] / 1e6
                   if rerank_model else 0.0)
    rewrite_cost = cost_of(_trace["rewrite_usage"], config.REWRITE_MODEL)
    if history is None:
        rewrite = None
    elif _trace["rewrite_in_time"] and result.search_query != row["question"]:
        rewrite = {"status": "rewritten", "question": result.search_query}
    elif _trace["rewrite_in_time"]:
        rewrite = {"status": "unchanged", "question": result.search_query}
    else:  # timed out or errored: the pipeline's fallback query was searched
        rewrite = {"status": "fell back", "question": result.search_query,
                   "error": _trace["rewrite_error"] or
                   f"no reply within {config.REWRITE_TIMEOUT_SECONDS}s"}

    record.update(
        behaviour=result.behaviour,
        answer=result.answer,
        cited_ids=result.cited_ids,
        mentioned_ids=mentioned_ids,
        context_ids=result.context_ids,
        retrieved_ids=retrieved_ids,
        retrieved=result.retrieved,
        best_similarity=result.similarity,
        search_query=result.search_query,
        rewrite=rewrite,
        latency={
            "rewrite_s": _trace["rewrite_s"],
            "search_s": _trace["search_s"],
            "rerank_s": _trace["rerank_s"],
            "answer_s": _trace["answer_s"],
            "total_s": total_s,
            "rate_limit_wait_s": _trace["rate_limit_wait_s"],
            "rate_limit_hits": _trace["rate_limit_hits"],
            "search_clean_s": _trace["search_s"] - _trace["rate_limit_wait_s"],
            "total_clean_s": total_s - _trace["rate_limit_wait_s"],
        },
        tokens={
            "embedding": _trace["embed_tokens"],
            "answer": _trace["answer_usage"],
            "rewrite": _trace["rewrite_usage"],
            "rerank": _trace["rerank_tokens"],
        },
        answer_model=_trace["answer_model"],
        cost_usd={"embedding": embed_cost, "rewrite": rewrite_cost, "answer": answer_cost,
                  "rerank": rerank_cost,
                  "pipeline": embed_cost + rewrite_cost + answer_cost + rerank_cost},
    )

    reasons: list[str] = []

    # a. behaviour
    behaviour_ok = result.behaviour == expected
    if not behaviour_ok:
        reasons.append(f"behaviour: expected {expected}, got {result.behaviour}")

    # retrieval hit (informational, not part of pass/fail)
    if expected_ids:
        record["retrieval_missing"] = unmet(expected_ids, retrieved_ids)
        record["retrieval_hit"] = not record["retrieval_missing"]
        record["reciprocal_rank"] = reciprocal_rank(expected_ids, retrieved_ids)

    citations_ok = facts_ok = None
    if expected != "not_covered":
        # b. citations: every expected ID cited, nothing invented
        missing = unmet(expected_ids, mentioned_ids)
        invented = [i for i in mentioned_ids if i not in real_ids]
        citations_ok = not missing and not invented
        if missing:
            reasons.append(f"missing citation(s): {', '.join(missing)}")
        if invented:
            reasons.append(f"invented rule ID(s): {', '.join(invented)}")
        record["citations"] = {"missing": missing, "invented": invented}

        # c. facts, judged by the grader model
        if result.behaviour == "not_covered":
            facts_ok = False
            reasons.append("facts: not checked, the assistant refused (no answer to grade)")
        elif not must and not must_not:
            facts_ok = True
        else:
            try:
                grade, usage, model = grade_facts(row["question"], result.answer, must, must_not)
                absent = [v.fact for v in grade.required if not v.present]
                present_bad = [v.fact for v in grade.forbidden if v.present]
                facts_ok = not absent and not present_bad
                for fact in absent:
                    reasons.append(f"missing fact: {fact!r}")
                for fact in present_bad:
                    reasons.append(f"forbidden statement present: {fact!r}")
                record["grade"] = grade.model_dump()
                record["grader_tokens"] = usage
                record["grader_model"] = model
                record["cost_usd"]["grading"] = cost_of(usage, model)
            except Exception as exc:
                facts_ok = False
                reasons.append(f"grader error: {type(exc).__name__}: {exc}")

    record["checks"] = {"behaviour": behaviour_ok, "citations": citations_ok, "facts": facts_ok}
    record["passed"] = behaviour_ok and citations_ok is not False and facts_ok is not False
    record["fail_reasons"] = reasons
    return record


# --- Report -------------------------------------------------------------------

def summarise(set_name: str, records: list[dict], started: str, wall_s: float,
              note: str | None = None) -> tuple[dict, str]:
    n = len(records)
    passed = sum(r["passed"] for r in records)

    categories: dict[str, list[dict]] = {}
    for r in records:
        categories.setdefault(r["category"], []).append(r)

    refusals = [r for r in records if r["expected_behaviour"] == "not_covered"]
    correct_refusals = sum(r.get("behaviour") == "not_covered" for r in refusals)
    covered = [r for r in records if r["expected_behaviour"] != "not_covered"]
    false_refusals = sum(r.get("behaviour") == "not_covered" for r in covered)

    with_ids = [r for r in records if "retrieval_hit" in r]
    hits = sum(r["retrieval_hit"] for r in with_ids)
    mrr = sum(r["reciprocal_rank"] for r in with_ids) / len(with_ids) if with_ids else None
    retrieval_by_category = {}
    for c, rs in categories.items():
        rs = [r for r in rs if "retrieval_hit" in r]
        if rs:
            retrieval_by_category[c] = {
                "hits": sum(r["retrieval_hit"] for r in rs),
                "total": len(rs),
                "mrr": sum(r["reciprocal_rank"] for r in rs) / len(rs),
            }

    latencies = {}
    for stage in ("rewrite_s", "search_s", "search_clean_s", "rerank_s", "answer_s",
                  "total_s", "total_clean_s", "rate_limit_wait_s"):
        values = [r["latency"][stage] for r in records
                  if r.get("latency", {}).get(stage) is not None]
        latencies[stage] = {"p50": percentile(values, 50), "p95": percentile(values, 95), "n": len(values)}

    ok = [r for r in records if "cost_usd" in r]
    pipeline_cost = sum(r["cost_usd"]["pipeline"] for r in ok)
    grading_cost = sum(r["cost_usd"].get("grading", 0.0) for r in ok)
    avg_pipeline = pipeline_cost / len(ok) if ok else 0.0
    reranked = [r for r in ok if r["latency"].get("rerank_s") is not None]
    rerank_stats = {
        "questions": len(reranked),
        "avg_tokens": (sum(r["tokens"]["rerank"] for r in reranked) / len(reranked)
                       if reranked else 0),
        "avg_cost": (sum(r["cost_usd"]["rerank"] for r in reranked) / len(reranked)
                     if reranked else 0.0),
    }
    avg_grading = grading_cost / len(ok) if ok else 0.0

    metrics = {
        "set": set_name,
        "started": started,
        "wall_clock_s": wall_s,
        "questions": n,
        "pass_rate": passed / n if n else None,
        "passed": passed,
        "pipeline_errors": [r["id"] for r in records if "error" in r],
        "per_category": {c: {"passed": sum(r["passed"] for r in rs), "total": len(rs)}
                         for c, rs in categories.items()},
        "correct_refusal": {"correct": correct_refusals, "total": len(refusals)},
        "false_refusal": {"count": false_refusals, "total": len(covered)},
        "retrieval_hit": {"hits": hits, "total": len(with_ids)},
        "mrr": mrr,
        "retrieval_by_category": retrieval_by_category,
        "rate_limit": {
            "questions_hit": sum(1 for r in records
                                 if r.get("latency", {}).get("rate_limit_hits")),
            "total_wait_s": sum(r.get("latency", {}).get("rate_limit_wait_s") or 0
                                for r in records),
        },
        "latency": latencies,
        "cost_usd": {
            "avg_pipeline_per_question": avg_pipeline,
            "rerank": rerank_stats,
            "avg_grading_per_question": avg_grading,
            "total_pipeline": pipeline_cost,
            "total_grading": grading_cost,
        },
        "similarity_threshold": config.SIMILARITY_THRESHOLD,
        "config": {
            "answer_model": config.ANSWER_MODEL,
            "answer_effort": config.ANSWER_EFFORT,
            "grader_model": config.GRADER_MODEL,
            "grader_effort": config.GRADER_EFFORT,
            "embedding_model": config.EMBEDDING_MODEL,
            "top_k": config.TOP_K,
            "max_context_rules": config.MAX_CONTEXT_RULES,
            "search_function": getattr(config, "HYBRID_SEARCH_FUNCTION", "hybrid_search"),
            "rerank_model": getattr(config, "RERANK_MODEL", None),
            "vector_weight": getattr(config, "VECTOR_WEIGHT", 1.0),
            "keyword_weight": getattr(config, "KEYWORD_WEIGHT", 1.0),
            "rewrite_timeout_s": config.REWRITE_TIMEOUT_SECONDS,
            "force_fallback": _force_fallback,
        },
        "note": note,
    }

    lines = [f"# Eval: {set_name} set — {started}", ""]
    if note:
        lines += [f"> **Note:** {note}", ""]
    lines.append(f"- **Overall pass rate:** {rate(passed, n)}")
    for c, rs in categories.items():
        lines.append(f"  - {c}: {rate(sum(r['passed'] for r in rs), len(rs))}")
    errored = [r for r in records if "error" in r]
    if errored:
        lines.append(f"- **Pipeline errors** (counted as failures, no result): "
                     f"{len(errored)} — {', '.join(r['id'] for r in errored)}")
    if refusals:
        lines.append(f"- **Correct-refusal rate** (not_covered questions refused): "
                     f"{rate(correct_refusals, len(refusals))}")
    if covered:
        lines.append(f"- **Wrongly refused** (covered questions answered as not_covered): "
                     f"{false_refusals}/{len(covered)}")
    if with_ids:
        lines.append(f"- **Retrieval hit rate** (all expected rules in top {config.TOP_K}): "
                     f"{rate(hits, len(with_ids))} · **MRR** (first expected rule's "
                     f"rank; 0 if missing): {mrr:.3f}")
        for c, v in retrieval_by_category.items():
            lines.append(f"  - {c}: hit {rate(v['hits'], v['total'])} · MRR {v['mrr']:.3f}")
    rs = metrics["cost_usd"]["rerank"]
    if rs["questions"]:
        lines.append(f"- **Rerank ({metrics['config']['rerank_model']}):** {rs['questions']}/{n} "
                     f"questions reranked, {rs['avg_tokens']:.0f} tokens and "
                     f"${rs['avg_cost']:.6f} per reranked question (list price; included "
                     "in the pipeline cost below)")
    lines.append(f"- **Average cost per question:** ${avg_pipeline:.5f} pipeline "
                 f"(+ ${avg_grading:.5f} grading)")
    rl = metrics["rate_limit"]
    lines.append(f"- **Voyage rate-limit waits:** {rl['questions_hit']}/{n} questions, "
                 f"{rl['total_wait_s']:.0f}s in total")
    lines += ["", "| Stage | p50 | p95 | n |", "|---|---|---|---|"]
    for stage, label in (("rewrite_s", "rewrite"),
                         ("search_clean_s", "retrieval (excl. rate-limit waits)"),
                         ("search_s", "retrieval (incl. rate-limit waits)"),
                         ("rerank_s", "rerank"),
                         ("answer_s", "answer"),
                         ("total_clean_s", "**total (excl. rate-limit waits)**"),
                         ("total_s", "total (incl. rate-limit waits)")):
        lat = latencies[stage]
        lines.append(f"| {label} | {fmt_s(lat['p50'])} | {fmt_s(lat['p95'])} | {lat['n']} |")
    lines.append("")
    lines.append("Rewrite runs only on follow-ups (it is ~0 for a chat's first question). "
                 "Retrieval = query embedding + hybrid search. Rerank = the Voyage "
                 "rerank call (not made for not_covered; not in retrieval). A rate-limit wait is the "
                 "time from a rate-limited Voyage request to the next attempt; the "
                 "\"excl.\" rows subtract it. Answer = the Haiku call (not made for "
                 "not_covered). The Phase 6 keep rule uses total p95 excl. rate-limit waits.")

    lines += ["", f"## Best raw similarity (cut-off = {config.SIMILARITY_THRESHOLD})", ""]
    lines += ["| ID | Similarity | Expected | Got | Question |", "|---|---|---|---|---|"]
    ranked = sorted(records, key=lambda r: -(r.get("best_similarity") or 0))
    for r in ranked:
        sim = r.get("best_similarity")
        lines.append(f"| {r['id']} | {'—' if sim is None else f'{sim:.3f}'} | "
                     f"{r['expected_behaviour']} | {r.get('behaviour', 'error')} | {r['question']} |")

    followups = [r for r in records if r.get("history")]
    if followups:
        lines += ["", "## Follow-up rewrites", "",
                  "Earlier turn → follow-up → the question actually searched. If a row "
                  "fails, compare the rewrite with the expected rules to see whether the "
                  "rewrite or the answer went wrong.", "",
                  "| ID | Result | Earlier question | Follow-up | Rewritten (searched) | Rewrite | RR |",
                  "|---|---|---|---|---|---|---|"]
        for r in followups:
            rw = r.get("rewrite") or {}
            rr = r.get("reciprocal_rank")
            rewrite_s = r.get("latency", {}).get("rewrite_s")
            lines.append(
                f"| {r['id']} | {'PASS' if r['passed'] else 'FAIL'} | "
                f"{r['history'][-1]['question']} | {r['question']} | "
                f"{rw.get('question', '—')} | {rw.get('status', 'error')}"
                f"{'' if rewrite_s is None else f' ({rewrite_s:.2f}s)'} | "
                f"{'—' if rr is None else f'{rr:.2f}'} |")

    failed = [r for r in records if not r["passed"]]
    lines += ["", f"## Failed questions ({len(failed)})", ""]
    if not failed:
        lines.append("None.")
    for r in failed:
        lines.append(f"- **{r['id']}** ({r['category']}) {r['question']}")
        if r.get("rewrite"):
            lines.append(f"  - searched as: {r['rewrite']['question']} "
                         f"({r['rewrite']['status']})")
        for reason in r["fail_reasons"]:
            lines.append(f"  - {reason}")
    lines.append("")
    return metrics, "\n".join(lines)


# --- Main ---------------------------------------------------------------------

def pause_after_previous_run() -> None:
    """Wait until EVAL_PAUSE_BETWEEN_RUNS_SECONDS have passed since the last run
    saved its results, so a run started straight after another one doesn't
    begin inside Voyage's full rate-limit window."""
    saved = list(RESULTS_DIR.glob("*.json"))
    if not saved:
        return
    since = time.time() - max(p.stat().st_mtime for p in saved)
    wait = config.EVAL_PAUSE_BETWEEN_RUNS_SECONDS - since
    if wait > 0:
        print(f"Previous run finished {since:.0f}s ago; pausing {wait:.0f}s "
              f"so Voyage's rate-limit window clears…")
        time.sleep(wait)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("set_name", choices=sorted(SETS), help="which question set to run")
    parser.add_argument("--final", action="store_true",
                        help="required to run the frozen test set")
    parser.add_argument("--limit", type=int, default=None,
                        help="only run the first N questions (for a quick check)")
    parser.add_argument("--force-fallback", action="store_true",
                        help="make every follow-up rewrite fail at once, so the "
                             "pipeline's fallback search query is used (followup set)")
    parser.add_argument("--note", default=None,
                        help="what changed since the last run; shown at the top of the summary")
    args = parser.parse_args()

    if args.set_name == "test" and not args.final:
        print("Refusing to run the frozen test set. It is run once, by the owner, "
              "with: uv run python eval/run_eval.py test --final", file=sys.stderr)
        return 2

    with SETS[args.set_name].open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if args.limit:
        rows = rows[: args.limit]

    global _force_fallback
    _force_fallback = args.force_fallback
    if _force_fallback:
        args.note = f"[forced fallback] {args.note or ''}".strip()
    pause_after_previous_run()
    install_instrumentation()
    real_ids = handbook_rule_ids()
    now = dt.datetime.now()
    started = now.strftime("%Y-%m-%d %H:%M")
    print(f"Running {len(rows)} questions from the {args.set_name} set "
          f"(at most one every {config.EVAL_MIN_SECONDS_PER_QUESTION}s)…")

    records: list[dict] = []
    wall_start = time.perf_counter()
    last_start = None
    for i, row in enumerate(rows, 1):
        if last_start is not None:
            wait = config.EVAL_MIN_SECONDS_PER_QUESTION - (time.perf_counter() - last_start)
            if wait > 0:
                time.sleep(wait)
        last_start = time.perf_counter()
        record = run_question(row, real_ids)
        records.append(record)
        sim = record.get("best_similarity")
        print(f"[{i}/{len(rows)}] {record['id']} {'PASS' if record['passed'] else 'FAIL'} "
              f"expected={record['expected_behaviour']} got={record.get('behaviour', 'error')} "
              f"sim={'—' if sim is None else f'{sim:.3f}'}"
              + (f"  searched: {record['rewrite']['question']!r}" if record.get("rewrite") else "")
              + (f"  ← {'; '.join(record['fail_reasons'])}" if not record["passed"] else ""))

    metrics, summary = summarise(args.set_name, records, started,
                                 time.perf_counter() - wall_start, note=args.note)

    RESULTS_DIR.mkdir(exist_ok=True)
    stem = f"{now.strftime('%Y-%m-%d_%H%M')}_{args.set_name}"
    if (RESULTS_DIR / f"{stem}.json").exists():  # two short runs in one minute
        stem = f"{now.strftime('%Y-%m-%d_%H%M%S')}_{args.set_name}"
    (RESULTS_DIR / f"{stem}.json").write_text(
        json.dumps({"metrics": metrics, "questions": records}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (RESULTS_DIR / f"{stem}_summary.md").write_text(summary, encoding="utf-8")

    print()
    print(summary)
    print(f"Saved results/{stem}.json and results/{stem}_summary.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
