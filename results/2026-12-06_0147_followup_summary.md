# Eval: followup set — 2026-12-06 01:47

> **Note:** Follow-up baseline, run 2

- **Overall pass rate:** 5/6 (83%)
  - followup: 5/6 (83%)
- **Correct-refusal rate** (not_covered questions refused): 1/1 (100%)
- **Wrongly refused** (covered questions answered as not_covered): 1/5
- **Retrieval hit rate** (all expected rules in top 5): 4/5 (80%) · **MRR** (first expected rule's rank; 0 if missing): 0.500
  - followup: hit 4/5 (80%) · MRR 0.500
- **Average cost per question:** $0.00047 pipeline (+ $0.00203 grading)
- **Voyage rate-limit waits:** 0/6 questions, 0s in total

| Stage | p50 | p95 | n |
|---|---|---|---|
| rewrite | 1.25s | 1.45s | 6 |
| retrieval (excl. rate-limit waits) | 1.18s | 1.97s | 6 |
| retrieval (incl. rate-limit waits) | 1.18s | 1.97s | 6 |
| answer | 1.87s | 2.97s | 5 |
| **total (excl. rate-limit waits)** | 4.64s | 5.70s | 6 |
| total (incl. rate-limit waits) | 4.64s | 5.70s | 6 |

Rewrite runs only on follow-ups (it is ~0 for a chat's first question). Retrieval = query embedding + hybrid search. A rate-limit wait is the time from a rate-limited Voyage request to the next attempt; the "excl." rows subtract it. Answer = the Haiku call (not made for not_covered). The Phase 6 keep rule uses total p95 excl. rate-limit waits.

## Best raw similarity (cut-off = 0.4)

| ID | Similarity | Expected | Got | Question |
|---|---|---|---|---|
| F02 | 0.560 | answer | answer | What about a cubicle? |
| F03 | 0.552 | route | route | He's asking if he can split it over three months instead. Can he? |
| F04 | 0.507 | not_covered | not_covered | Is there a dishwasher in there? |
| F06 | 0.447 | route | route | He cancelled 2 hours before but says it was an emergency. Can we let it go? |
| F05 | 0.444 | answer | answer | How long do we keep lost property? |
| F01 | 0.261 | answer | not_covered | And for the whole day? |

## Follow-up rewrites

Earlier turn → follow-up → the question actually searched. If a row fails, compare the rewrite with the expected rules to see whether the rewrite or the answer went wrong.

| ID | Result | Earlier question | Follow-up | Rewritten (searched) | Rewrite | RR |
|---|---|---|---|---|---|---|
| F01 | FAIL | How much is the Boardroom per hour? | And for the whole day? | And for the whole day? | fell back to original (1.50s) | 0.00 |
| F02 | PASS | Do private office clients get meeting room hours included? | What about a cubicle? | Do cubicle clients get meeting room hours included? | rewritten (1.25s) | 0.50 |
| F03 | PASS | A client's balance is 10 days overdue, what do I send? | He's asking if he can split it over three months instead. Can he? | Can a client whose balance is 10 days overdue split the payment over three monthly instalments instead? | rewritten (1.25s) | 0.50 |
| F04 | PASS | Can members use the kitchen? | Is there a dishwasher in there? | Is there a dishwasher in the shared kitchens on both floors at Northgate Workspace? | rewritten (1.13s) | — |
| F05 | PASS | How much is a Flex Desk membership? | How long do we keep lost property? | How long does Northgate Workspace keep lost property? | rewritten (1.12s) | 1.00 |
| F06 | PASS | Can a client cancel a meeting room booking? | He cancelled 2 hours before but says it was an emergency. Can we let it go? | Can a client who cancelled a meeting room booking 2 hours before the start time, citing an emergency, be exempted from the full cancellation charge? | rewritten (1.30s) | 0.50 |

## Failed questions (1)

- **F01** (followup) And for the whole day?
  - searched as: And for the whole day? (fell back to original)
  - behaviour: expected answer, got not_covered
  - missing citation(s): CO-3.5
  - facts: not checked, the assistant refused (no answer to grade)
