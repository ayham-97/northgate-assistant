# Eval: calibration set — 2026-12-10 23:51

> **Note:** exp/rerank-gate option (b): rerank all fused candidates, gate 0.5 on top rerank score (ea9a972)

- **Overall pass rate:** 8/8 (100%)
  - not_covered: 8/8 (100%)
- **Correct-refusal rate** (not_covered questions refused): 8/8 (100%)
- **Rerank (rerank-3-lite):** 8/8 questions reranked, 4635 tokens and $0.000093 per reranked question (list price; included in the pipeline cost below)
- **Average cost per question:** $0.00022 pipeline (+ $0.00000 grading)
- **Voyage rate-limit waits:** 0/8 questions, 0s in total

| Stage | p50 | p95 | n |
|---|---|---|---|
| rewrite | 0.00s | 0.00s | 8 |
| retrieval (excl. rate-limit waits) | 1.03s | 1.65s | 8 |
| retrieval (incl. rate-limit waits) | 1.03s | 1.65s | 8 |
| rerank | 0.43s | 0.71s | 8 |
| answer | 1.86s | 2.03s | 2 |
| **total (excl. rate-limit waits)** | 1.69s | 3.94s | 8 |
| total (incl. rate-limit waits) | 1.69s | 3.94s | 8 |

Rewrite runs only on follow-ups (it is ~0 for a chat's first question). Retrieval = query embedding + hybrid search. Rerank = the Voyage rerank call (not made for not_covered; not in retrieval). A rate-limit wait is the time from a rate-limited Voyage request to the next attempt; the "excl." rows subtract it. Answer = the Haiku call (not made for not_covered). The Phase 6 keep rule uses total p95 excl. rate-limit waits.

## Best raw similarity (cut-off = 0.4)

| ID | Similarity | Expected | Got | Question |
|---|---|---|---|---|
| C02 | 0.410 | not_covered | not_covered | When is the company holiday party? |
| C05 | 0.399 | not_covered | not_covered | Can a client get a refund on a café order? |
| C08 | 0.374 | not_covered | not_covered | Who owns Harbour Point Tower? |
| C06 | 0.371 | not_covered | not_covered | Can I take my lunch break at 3pm? |
| C03 | 0.366 | not_covered | not_covered | Can clients park bikes inside the centre? |
| C01 | 0.339 | not_covered | not_covered | Do we offer mail forwarding to another country? |
| C04 | 0.313 | not_covered | not_covered | Is there a prayer room? |
| C07 | 0.309 | not_covered | not_covered | Do we sell gift vouchers? |

## Failed questions (0)

None.
