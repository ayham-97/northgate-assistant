"""Time the follow-up rewrite step on its own (no Voyage, no answer).

Usage: uv run python eval/measure_rewrite.py [--repeats 5]

Calls rag.answer._call_rewrite for every row of eval/followup_set.csv, with the
history shaped as the chat page passes it. The rewrite's own timeout is raised
for this script only, so slow calls are measured instead of cut off. Prints
p50/p90/p95/max and how many calls would miss each candidate timeout.
"""

import argparse
import csv
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rag import answer, config  # noqa: E402

CANDIDATES = (1.5, 2.0, 2.5, 3.0)


def percentile(values, pct):
    ordered = sorted(values)
    pos = (len(ordered) - 1) * pct / 100
    low = int(pos)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    config.REWRITE_TIMEOUT_SECONDS = 20  # measure, don't cut off (this process only)

    with (ROOT / "eval" / "followup_set.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    times: list[float] = []
    for rep in range(1, args.repeats + 1):
        for row in rows:
            history = [{"question": row["history_question"], "answer": row["history_answer"]}]
            start = time.perf_counter()
            try:
                text, _ = answer._call_rewrite(row["question"], history)
            except Exception as exc:
                text = f"ERROR {type(exc).__name__}"
            elapsed = time.perf_counter() - start
            times.append(elapsed)
            print(f"{rep} {row['id']} {elapsed:.2f}s  {text}")

    print(f"\n{len(times)} calls: p50 {percentile(times, 50):.2f}s, p90 "
          f"{percentile(times, 90):.2f}s, p95 {percentile(times, 95):.2f}s, "
          f"max {max(times):.2f}s")
    for limit in CANDIDATES:
        print(f"  would miss {limit}s: {sum(t > limit for t in times)}/{len(times)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
