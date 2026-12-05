# Phase 6 decisions

Every Phase 6 experiment gets an entry here, kept or dropped, with its numbers.
Keep rule (also in CLAUDE.md): kept if, averaged over two dev runs, (a) the 30-question
dev pass rate doesn't drop, (b) it improves retrieval hit rate or MRR, or fixes D24 — or it
reduces latency or cost with no quality loss — and (c) total p95 latency excluding
rate-limit waits rises by at most 1 s (unless quality improves and p95 stays under 8 s).
The "Applies when" removal is kept if quality holds steady.

Dev set only (30 questions); the test set is not run until Phase 8.

## Baseline (2026-12-06, no assistant change)

Runs: `results/2026-12-06_0030_dev`, `_0040_dev` (before MRR / clean latency existed;
MRR recomputed from their saved retrievals) and `_0129_dev` ("Phase 6 baseline v2").

| | 0030 | 0040 | 0129 (v2) |
|---|---|---|---|
| Pass rate | 29/30 | 29/30 | 29/30 |
| D01–D15 / D16–D30 | 15 / 14 | 15 / 14 | 15 / 14 |
| Retrieval hit | 22/24 | 22/24 | 22/24 |
| MRR | 0.833 | 0.833 | 0.833 |
| Total p95 excl. rate-limit waits | 5.14 s | ≈ 5.0 s (estimate) | 6.14 s |
| Rate-limit waits | none | 20/30 questions | none |
| Pipeline cost / question | $0.00047 | $0.00047 | $0.00047 |

- Per category (all three runs): direct 10/10, connected 9/10, route 4/4, not_covered 6/6.
  Retrieval by category (v2): direct hit 10/10, MRR 0.900; connected 9/10, 0.850;
  route 3/4, 0.625.
- Only failure, every run: D24 (outgoings discount). RN-1.5 ("discounts apply to rent
  only") is not retrieved, so the answer escalates to the Centre Manager, is labelled
  "route", and never says "rent only". D24 stays labelled "answer"; the handbook is not
  changed to fix it.
- Retrieval misses: D12 (CO-5.2 / AP-1.4 not retrieved; question still passes) and D24.
  Below rank 1: D02, D20, D25 at rank 2; D12, D23 at rank 4.
- Reference for comparisons: pass 29/30, hit 22/24, MRR 0.833, total p95 excl. waits
  ≈ 5.6 s (mean of the two measured clean runs, 0030 and 0129).
- Run 0040 started straight after 0030 and stayed rate-limited for most of the run; the
  eval now pauses 60 s after the previous run and reports latency without the waits.
