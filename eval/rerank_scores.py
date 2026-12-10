"""Read-only diagnostic for the rerank gate (exp/rerank-gate, option b).

For each question in the given sets: embed it, run the live hybrid search with
match_count = 2 x HYBRID_CANDIDATES (every fused candidate), rerank all of
them with RERANK_MODEL, and print the top rerank score next to the best raw
cosine of the fused top TOP_K (today's cut-off input) and the expected
behaviour. Used to choose RERANK_GATE from the dev and calibration sets only:
never run it on short_set or the test set before the gate is fixed.

    uv run python eval/rerank_scores.py dev calibration

Writes results/<date>_<time>_rerank_scores.md. Doesn't call Claude, doesn't
write to Supabase.
"""

from __future__ import annotations

import csv
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rag import clients, config  # noqa: E402

ALLOWED = {
    "dev": ROOT / "eval" / "dev_set.csv",
    "calibration": ROOT / "eval" / "calibration_set.csv",
}


def scores(question: str) -> dict:
    emb = clients.embed([question], input_type="query")[0]
    rows = (
        clients.with_retries(
            lambda: clients.supabase()
            .rpc(
                config.HYBRID_SEARCH_FUNCTION,
                {
                    "query_text": question,
                    "query_embedding": emb,
                    "match_count": 2 * config.HYBRID_CANDIDATES,
                    "candidate_count": config.HYBRID_CANDIDATES,
                    "rrf_k": config.RRF_K,
                    "vector_weight": config.VECTOR_WEIGHT,
                    "keyword_weight": config.KEYWORD_WEIGHT,
                },
            )
            .execute(),
            "search",
        ).data
        or []
    )
    cosine = max((r["similarity"] for r in rows[: config.TOP_K]), default=None)
    reply = clients.rerank(question, [r["content"] for r in rows])
    top = reply.results[0]
    return {
        "n": len(rows),
        "cosine": cosine,
        "rerank": top.relevance_score,
        "top_rule": rows[top.index]["rule_id"],
        "second": reply.results[1].relevance_score if len(reply.results) > 1 else None,
    }


def main() -> int:
    names = sys.argv[1:] or ["dev", "calibration"]
    bad = [n for n in names if n not in ALLOWED]
    if bad:
        print(f"Only {sorted(ALLOWED)} may be used to choose the gate, not {bad}.")
        return 2
    lines = [
        "# Rerank-gate diagnostic",
        "",
        f"{datetime.now():%Y-%m-%d %H:%M}, sets: {', '.join(names)}, "
        f"{config.RERANK_MODEL}, all fused candidates reranked.",
        "",
        "| id | expected | candidates | best cosine (top 5) | top rerank | 2nd rerank | top rule | question |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name in names:
        with ALLOWED[name].open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                s = scores(row["question"])
                lines.append(
                    f"| {row['id']} | {row['expected_behaviour']} | {s['n']} | "
                    f"{s['cosine']:.3f} | {s['rerank']:.3f} | {s['second']:.3f} | "
                    f"{s['top_rule']} | {row['question']} |"
                )
                print(lines[-1], flush=True)
                time.sleep(config.EVAL_MIN_SECONDS_PER_QUESTION)
    out = ROOT / "results" / f"{datetime.now():%Y-%m-%d_%H%M}_rerank_scores.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nWritten: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
