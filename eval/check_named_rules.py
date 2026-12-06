"""Sanity check: a rule named by ID in the question must come back 1st.

Usage: uv run python eval/check_named_rules.py

Runs the search the assistant uses (config.HYBRID_SEARCH_FUNCTION) for a few
questions that name a rule ID, once per keyword weight in KEYWORD_WEIGHTS
(vector weight from config), and checks the named rule is ranked 1st of the
config.TOP_K rules returned. With a reranker (config.RERANK_MODEL) the search
returns the fused top RERANK_CANDIDATES and rag.answer.rerank() makes the final
top TOP_K, as in the live pipeline; the check is on that final order. Also shows its vector rank ("—" = outside the
vector top candidates, i.e. it was found by the keyword search only). Not part
of the dev set: no answer or grading, search only. Exits non-zero on any miss.

Writes results/<date>_<time>_named_rule_check.md and .json.
"""

from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rag import answer, clients, config  # noqa: E402

QUESTIONS = [
    ("What does BI-3.2 say?", "BI-3.2"),
    ("Explain RN-1.5", "RN-1.5"),
    ("Is MR-1.4 about cancellations?", "MR-1.4"),
]
KEYWORD_WEIGHTS = (1.0, 0.5, 0.25)


def main() -> int:
    function = config.HYBRID_SEARCH_FUNCTION
    results = []
    for question, rule_id in QUESTIONS:
        embedding = clients.embed([question], input_type="query")[0]
        for weight in KEYWORD_WEIGHTS:
            rows = clients.with_retries(
                lambda: clients.supabase().rpc(function, {
                    "query_text": question,
                    "query_embedding": embedding,
                    "match_count": getattr(config, "RERANK_CANDIDATES", config.TOP_K),
                    "candidate_count": config.HYBRID_CANDIDATES,
                    "rrf_k": config.RRF_K,
                    "vector_weight": config.VECTOR_WEIGHT,
                    "keyword_weight": weight,
                }).execute(),
                function,
            ).data or []
            if getattr(config, "RERANK_MODEL", None):
                rows, _ = answer.rerank(question, rows)
            ids = [r["rule_id"] for r in rows]
            hit = next((r for r in rows if r["rule_id"] == rule_id), None)
            results.append({
                "question": question, "rule_id": rule_id, "keyword_weight": weight,
                "first": ids[0] if ids else None, "passed": bool(ids) and ids[0] == rule_id,
                "vector_rank": hit and hit["vector_rank"],
                "keyword_rank": hit and hit["keyword_rank"],
                "returned": ids,
            })
            r = results[-1]
            print(f"{'PASS' if r['passed'] else 'FAIL'} kw={weight:<4} {rule_id}: {ids}")

    passed = sum(r["passed"] for r in results)
    now = dt.datetime.now()
    stem = f"{now.strftime('%Y-%m-%d_%H%M')}_named_rule_check"
    lines = [
        f"# Named-rule check — {now.strftime('%Y-%m-%d %H:%M')}", "",
        f"`{function}`, vector weight {config.VECTOR_WEIGHT}, top {config.TOP_K}"
        + (f" after reranking the fused top {config.RERANK_CANDIDATES} with "
           f"`{config.RERANK_MODEL}`" if getattr(config, "RERANK_MODEL", None) else "")
        + ". "
        f"Passed {passed}/{len(results)}: the named rule must be ranked 1st. "
        "Vector rank \"—\" = outside the vector top "
        f"{config.HYBRID_CANDIDATES} (found by the keyword search only).", "",
        "| Question | Named rule | Keyword weight | 1st returned | Pass | Vector rank | Keyword rank | Returned |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        vr = "—" if r["vector_rank"] is None else r["vector_rank"]
        kr = "—" if r["keyword_rank"] is None else r["keyword_rank"]
        lines.append(f"| {r['question']} | {r['rule_id']} | {r['keyword_weight']} | {r['first']} | "
                     f"{'yes' if r['passed'] else 'NO'} | {vr} | {kr} | {', '.join(r['returned'])} |")
    out = ROOT / "results"
    (out / f"{stem}.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (out / f"{stem}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{passed}/{len(results)} passed. Saved results/{stem}.md and .json")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
