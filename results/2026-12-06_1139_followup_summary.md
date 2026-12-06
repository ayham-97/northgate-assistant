# Eval: followup set — 2026-12-06 11:39

> **Note:** [forced fallback] Rewrite experiment: NEW fallback (previous + follow-up joined)

- **Overall pass rate:** 6/6 (100%)
  - followup: 6/6 (100%)
- **Correct-refusal rate** (not_covered questions refused): 1/1 (100%)
- **Wrongly refused** (covered questions answered as not_covered): 0/5
- **Retrieval hit rate** (all expected rules in top 5): 5/5 (100%) · **MRR** (first expected rule's rank; 0 if missing): 0.650
  - followup: hit 5/5 (100%) · MRR 0.650
- **Average cost per question:** $0.00051 pipeline (+ $0.00253 grading)
- **Voyage rate-limit waits:** 1/6 questions, 21s in total

| Stage | p50 | p95 | n |
|---|---|---|---|
| rewrite | 0.00s | 0.00s | 6 |
| retrieval (excl. rate-limit waits) | 1.06s | 6.73s | 6 |
| retrieval (incl. rate-limit waits) | 1.06s | 18.70s | 6 |
| answer | 2.37s | 3.04s | 6 |
| **total (excl. rate-limit waits)** | 3.65s | 12.11s | 6 |
| total (incl. rate-limit waits) | 3.65s | 22.73s | 6 |

Rewrite runs only on follow-ups (it is ~0 for a chat's first question). Retrieval = query embedding + hybrid search. A rate-limit wait is the time from a rate-limited Voyage request to the next attempt; the "excl." rows subtract it. Answer = the Haiku call (not made for not_covered). The Phase 6 keep rule uses total p95 excl. rate-limit waits.

## Best raw similarity (cut-off = 0.4)

| ID | Similarity | Expected | Got | Question |
|---|---|---|---|---|
| F02 | 0.603 | answer | answer | What about a cubicle? |
| F01 | 0.576 | answer | answer | And for the whole day? |
| F03 | 0.570 | route | route | He's asking if he can split it over three months instead. Can he? |
| F04 | 0.536 | not_covered | not_covered | Is there a dishwasher in there? |
| F05 | 0.499 | answer | answer | How long do we keep lost property? |
| F06 | 0.490 | route | route | He cancelled 2 hours before but says it was an emergency. Can we let it go? |

## Follow-up rewrites

Earlier turn → follow-up → the question actually searched. If a row fails, compare the rewrite with the expected rules to see whether the rewrite or the answer went wrong.

| ID | Result | Earlier question | Follow-up | Rewritten (searched) | Rewrite | RR |
|---|---|---|---|---|---|---|
| F01 | PASS | How much is the Boardroom per hour? | And for the whole day? | How much is the Boardroom per hour? And for the whole day? | fell back (0.00s) | 1.00 |
| F02 | PASS | Do private office clients get meeting room hours included? | What about a cubicle? | Do private office clients get meeting room hours included? What about a cubicle? | fell back (0.00s) | 0.50 |
| F03 | PASS | A client's balance is 10 days overdue, what do I send? | He's asking if he can split it over three months instead. Can he? | A client's balance is 10 days overdue, what do I send? He's asking if he can split it over three months instead. Can he? | fell back (0.00s) | 0.25 |
| F04 | PASS | Can members use the kitchen? | Is there a dishwasher in there? | Can members use the kitchen? Is there a dishwasher in there? | fell back (0.00s) | — |
| F05 | PASS | How much is a Flex Desk membership? | How long do we keep lost property? | How much is a Flex Desk membership? How long do we keep lost property? | fell back (0.00s) | 0.50 |
| F06 | PASS | Can a client cancel a meeting room booking? | He cancelled 2 hours before but says it was an emergency. Can we let it go? | Can a client cancel a meeting room booking? He cancelled 2 hours before but says it was an emergency. Can we let it go? | fell back (0.00s) | 1.00 |

## Failed questions (0)

None.
