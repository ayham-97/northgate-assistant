# Eval: followup set — 2026-12-06 19:04

> **Note:** Exp 5 contextual retrieval, version B, run 2

- **Overall pass rate:** 6/6 (100%)
  - followup: 6/6 (100%)
- **Correct-refusal rate** (not_covered questions refused): 1/1 (100%)
- **Wrongly refused** (covered questions answered as not_covered): 0/5
- **Retrieval hit rate** (all expected rules in top 5): 5/5 (100%) · **MRR** (first expected rule's rank; 0 if missing): 1.000
  - followup: hit 5/5 (100%) · MRR 1.000
- **Rerank (rerank-3-lite):** 6/6 questions reranked, 3575 tokens and $0.000071 per reranked question (list price; included in the pipeline cost below)
- **Average cost per question:** $0.00061 pipeline (+ $0.00252 grading)
- **Voyage rate-limit waits:** 0/6 questions, 0s in total

| Stage | p50 | p95 | n |
|---|---|---|---|
| rewrite | 1.10s | 1.74s | 6 |
| retrieval (excl. rate-limit waits) | 0.97s | 1.73s | 6 |
| retrieval (incl. rate-limit waits) | 0.97s | 1.73s | 6 |
| rerank | 0.51s | 0.64s | 6 |
| answer | 2.18s | 2.50s | 6 |
| **total (excl. rate-limit waits)** | 5.22s | 6.50s | 6 |
| total (incl. rate-limit waits) | 5.22s | 6.50s | 6 |

Rewrite runs only on follow-ups (it is ~0 for a chat's first question). Retrieval = query embedding + hybrid search. Rerank = the Voyage rerank call (not made for not_covered; not in retrieval). A rate-limit wait is the time from a rate-limited Voyage request to the next attempt; the "excl." rows subtract it. Answer = the Haiku call (not made for not_covered). The Phase 6 keep rule uses total p95 excl. rate-limit waits.

## Best raw similarity (cut-off = 0.4)

| ID | Similarity | Expected | Got | Question |
|---|---|---|---|---|
| F02 | 0.563 | answer | answer | What about a cubicle? |
| F03 | 0.551 | route | route | He's asking if he can split it over three months instead. Can he? |
| F01 | 0.549 | answer | answer | And for the whole day? |
| F04 | 0.517 | not_covered | not_covered | Is there a dishwasher in there? |
| F05 | 0.447 | answer | answer | How long do we keep lost property? |
| F06 | 0.401 | route | route | He cancelled 2 hours before but says it was an emergency. Can we let it go? |

## Follow-up rewrites

Earlier turn → follow-up → the question actually searched. If a row fails, compare the rewrite with the expected rules to see whether the rewrite or the answer went wrong.

| ID | Result | Earlier question | Follow-up | Rewritten (searched) | Rewrite | RR |
|---|---|---|---|---|---|---|
| F01 | PASS | How much is the Boardroom per hour? | And for the whole day? | What is the rental rate for the Boardroom (20 people) for a whole day? | rewritten (1.92s) | 1.00 |
| F02 | PASS | Do private office clients get meeting room hours included? | What about a cubicle? | Do cubicle clients get meeting room hours included? | rewritten (1.01s) | 1.00 |
| F03 | PASS | A client's balance is 10 days overdue, what do I send? | He's asking if he can split it over three months instead. Can he? | Can a client whose balance is 10 days overdue split the payment over three months instead? | rewritten (1.06s) | 1.00 |
| F04 | PASS | Can members use the kitchen? | Is there a dishwasher in there? | Is there a dishwasher in the shared kitchens on both floors at Northgate Workspace? | rewritten (1.19s) | — |
| F05 | PASS | How much is a Flex Desk membership? | How long do we keep lost property? | How long does Northgate Workspace keep lost property? | rewritten (0.97s) | 1.00 |
| F06 | PASS | Can a client cancel a meeting room booking? | He cancelled 2 hours before but says it was an emergency. Can we let it go? | Can a client who cancelled a meeting room booking 2 hours before the start time, citing an emergency, be exempted from the full late-cancellation charge? | rewritten (1.14s) | 1.00 |

## Failed questions (0)

None.
