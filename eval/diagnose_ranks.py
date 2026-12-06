"""Diagnostic: where do the expected rules rank in hybrid search?

Usage: uv run python eval/diagnose_ranks.py [dev]

For every answerable question in the set where an expected rule is not ranked
1st, shows each expected rule's vector rank, keyword rank and fused rank among
the hybrid search candidates (config.HYBRID_CANDIDATES per search, as live),
its raw cosine similarity, and the top 5 rules ranked above it. A rule outside
the candidates is looked up again with every rule as a candidate, to show how
far off it is. Read-only: calls the same search RPC (and weights) as rag/answer.py,
with the question as typed (first question of a chat, no rewrite).

Writes results/<date>_<time>_<set>_rank_diagnostic.md and .json.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rag import clients, config  # noqa: E402

SETS = {"dev": ROOT / "eval" / "dev_set.csv"}
ALL_RULES = 500  # "every rule" for the out-of-candidates lookup
FUNCTION = getattr(config, "HYBRID_SEARCH_FUNCTION", "hybrid_search")
RERANK = getattr(config, "RERANK_MODEL", None)
WEIGHTS = ({"vector_weight": config.VECTOR_WEIGHT, "keyword_weight": config.KEYWORD_WEIGHT}
           if FUNCTION != "hybrid_search" else {})


def search(question: str, embedding: list[float], candidates: int) -> list[dict]:
    rows = clients.with_retries(
        lambda: clients.supabase().rpc(
            FUNCTION,
            {
                **WEIGHTS,
                "query_text": question,
                "query_embedding": embedding,
                "match_count": 2 * candidates,  # the whole fused list
                "candidate_count": candidates,
                "rrf_k": config.RRF_K,
            },
        ).execute(),
        FUNCTION,
    ).data or []
    for i, row in enumerate(rows, 1):
        row["fused_rank"] = i
    return rows


def apply_rerank(question: str, live: list[dict]) -> list[dict]:
    """Final order as in rag/answer.py: named rules first, then the other
    fused top RERANK_CANDIDATES reranked. Sets "final_rank" and "rerank_score"
    on those rows; rows outside the candidates get final_rank None."""
    for r in live:
        r["final_rank"], r["rerank_score"] = None, None
    candidates = live[: config.RERANK_CANDIDATES]
    named = [c for c in candidates if c.get("named")]
    others = [c for c in candidates if not c.get("named")]
    reply = clients.rerank(question, [c["content"] for c in others])
    order = named + [others[x.index] for x in reply.results]
    for x in reply.results:
        others[x.index]["rerank_score"] = x.relevance_score
    for i, r in enumerate(order, 1):
        r["final_rank"] = i
    return order


def fmt_rank(value) -> str:
    return "—" if value is None else str(value)


def main() -> int:
    set_name = sys.argv[1] if len(sys.argv) > 1 else "dev"
    with SETS[set_name].open(newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["expected_behaviour"] != "not_covered"]

    report: list[dict] = []
    for row in rows:
        entries = [e.strip() for e in row["expected_rule_ids"].split(";") if e.strip()]
        wanted = [alt.strip() for e in entries for alt in e.split("|")]
        embedding = clients.embed([row["question"]], input_type="query")[0]
        live = search(row["question"], embedding, config.HYBRID_CANDIDATES)
        by_id = {r["rule_id"]: r for r in live}
        # The order the answer uses: fused, or reranked when RERANK is set.
        rank_key = "fused_rank"
        final = live
        if RERANK:
            final = apply_rerank(row["question"], live)
            rank_key = "final_rank"

        # Skip questions where every expected entry has a rule at fused rank 1
        # (only possible with a single entry).
        best_per_entry = [
            min((by_id[a.strip()][rank_key] for a in e.split("|")
                 if a.strip() in by_id and by_id[a.strip()][rank_key] is not None),
                default=None)
            for e in entries
        ]
        if all(rank == 1 for rank in best_per_entry):
            continue

        full = None
        rules = []
        for rule_id in wanted:
            hit = by_id.get(rule_id)
            if hit:
                pos = hit[rank_key]
                above = final if pos is None else [r for r in final if r[rank_key] < pos]
                rules.append({
                    "rule_id": rule_id, "in_candidates": True,
                    "vector_rank": hit["vector_rank"], "keyword_rank": hit["keyword_rank"],
                    "fused_rank": hit["fused_rank"], "similarity": hit["similarity"],
                    "rerank_rank": hit.get("final_rank"), "rerank_score": hit.get("rerank_score"),
                    "in_top_k": pos is not None and pos <= config.TOP_K,
                    "lost_to": [{k: r.get(k) for k in ("rule_id", "fused_rank", "vector_rank",
                                                       "keyword_rank", "similarity",
                                                       "final_rank", "rerank_score")}
                                for r in above[:5]],
                })
            else:
                if full is None:
                    full = {r["rule_id"]: r for r in search(row["question"], embedding, ALL_RULES)}
                f = full.get(rule_id, {})
                rules.append({
                    "rule_id": rule_id, "in_candidates": False,
                    "vector_rank_all": f.get("vector_rank"),
                    "keyword_rank_all": f.get("keyword_rank"),
                    "similarity": f.get("similarity"),
                    "in_top_k": False,
                    "lost_to": [{k: r.get(k) for k in ("rule_id", "fused_rank", "vector_rank",
                                                       "keyword_rank", "similarity",
                                                       "final_rank", "rerank_score")}
                                for r in final[:5]],
                })
        report.append({"id": row["id"], "question": row["question"],
                       "expected": entries, "candidates": len(live), "rules": rules})
        print(row["id"], [(r["rule_id"], r.get("fused_rank", "out"), r.get("rerank_rank"))
                          for r in rules])

    now = dt.datetime.now()
    tag = f"_kw{WEIGHTS['keyword_weight']:g}" if WEIGHTS else ""
    tag += "_rerank" if RERANK else ""
    stem = f"{now.strftime('%Y-%m-%d_%H%M')}_{set_name}_rank_diagnostic{tag}"
    lines = [
        f"# Rank diagnostic: {set_name} set — {now.strftime('%Y-%m-%d %H:%M')}", "",
        f"Hybrid search as live (`{FUNCTION}`"
        + (f", vector weight {WEIGHTS['vector_weight']}, keyword weight "
           f"{WEIGHTS['keyword_weight']}" if WEIGHTS else "")
        + (f", then the fused top {config.RERANK_CANDIDATES} reranked with `{RERANK}`; "
           "\"Rerank rank\" is the final position (named rules first), the one used"
           if RERANK else "")
        + f"): {config.HYBRID_CANDIDATES} candidates per search (vector, "
        f"keyword), merged with RRF (k = {config.RRF_K}); the top {config.TOP_K} fused go to "
        "the answer. Questions searched as typed (first question of a chat). Listed: every "
        "answerable question where an expected rule is not ranked 1st. Ranks are 1-based; "
        "— = not in that search's top 20. A rule outside the candidates shows its rank "
        "among all rules instead (\"all:\"). Read-only diagnostic, no code changes.", "",
    ]
    for q in report:
        lines += [f"## {q['id']} — {q['question']}", "",
                  f"Expected: {'; '.join(q['expected'])} · candidates in the fused list: "
                  f"{q['candidates']}", "",
                  ("| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |"
                   if RERANK else
                   "| Rule | Vector rank | Keyword rank | Fused rank | Cosine | In top 5 | Lost to (fused rank: rule, vec/kw, cos) |"),
                  "|---|---|---|---|---|---|---|---|---|" if RERANK else "|---|---|---|---|---|---|---|"]
        for r in q["rules"]:
            if RERANK:
                lost = ", ".join(
                    f"{l['final_rank']}: {l['rule_id']} ({fmt_rank(l['vector_rank'])}/"
                    f"{fmt_rank(l['keyword_rank'])}/{l['fused_rank']}, {l['similarity']:.3f})"
                    for l in r["lost_to"]) or "—"
            else:
                lost = ", ".join(
                    f"{l['fused_rank']}: {l['rule_id']} ({fmt_rank(l['vector_rank'])}/"
                    f"{fmt_rank(l['keyword_rank'])}, {l['similarity']:.3f})" for l in r["lost_to"]
                ) or "—"
            sim = "—" if r["similarity"] is None else f"{r['similarity']:.3f}"
            if r["in_candidates"]:
                ranks = (f"{fmt_rank(r['vector_rank'])} | {fmt_rank(r['keyword_rank'])} | "
                         f"{r['fused_rank']}")
                if RERANK:
                    score = r.get("rerank_score")
                    ranks += (f" | {fmt_rank(r.get('rerank_rank'))} | "
                              f"{'—' if score is None else f'{score:.3f}'}")
            else:
                ranks = (f"all: {fmt_rank(r['vector_rank_all'])} | "
                         f"all: {fmt_rank(r['keyword_rank_all'])} | not a candidate")
                if RERANK:
                    ranks += " | — | —"
            lines.append(f"| {r['rule_id']} | {ranks} | {sim} | "
                         f"{'yes' if r['in_top_k'] else 'no'} | {lost} |")
        lines.append("")

    out = ROOT / "results"
    (out / f"{stem}.json").write_text(json.dumps(report, indent=2, ensure_ascii=False),
                                      encoding="utf-8")
    (out / f"{stem}.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved results/{stem}.md and .json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
