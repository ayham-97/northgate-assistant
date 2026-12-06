# Eval: followup set — 2026-12-06 11:37

> **Note:** [forced fallback] Rewrite experiment: OLD fallback (follow-up alone)

- **Overall pass rate:** 4/6 (67%)
  - followup: 4/6 (67%)
- **Correct-refusal rate** (not_covered questions refused): 1/1 (100%)
- **Wrongly refused** (covered questions answered as not_covered): 2/5
- **Retrieval hit rate** (all expected rules in top 5): 4/5 (80%) · **MRR** (first expected rule's rank; 0 if missing): 0.800
  - followup: hit 4/5 (80%) · MRR 0.800
- **Average cost per question:** $0.00025 pipeline (+ $0.00145 grading)
- **Voyage rate-limit waits:** 0/6 questions, 0s in total

| Stage | p50 | p95 | n |
|---|---|---|---|
| rewrite | 0.00s | 0.07s | 6 |
| retrieval (excl. rate-limit waits) | 1.22s | 2.68s | 6 |
| retrieval (incl. rate-limit waits) | 1.22s | 2.68s | 6 |
| answer | 2.72s | 2.85s | 3 |
| **total (excl. rate-limit waits)** | 3.35s | 4.59s | 6 |
| total (incl. rate-limit waits) | 3.35s | 4.59s | 6 |

Rewrite runs only on follow-ups (it is ~0 for a chat's first question). Retrieval = query embedding + hybrid search. A rate-limit wait is the time from a rate-limited Voyage request to the next attempt; the "excl." rows subtract it. Answer = the Haiku call (not made for not_covered). The Phase 6 keep rule uses total p95 excl. rate-limit waits.

## Best raw similarity (cut-off = 0.4)

| ID | Similarity | Expected | Got | Question |
|---|---|---|---|---|
| F03 | 0.472 | route | route | He's asking if he can split it over three months instead. Can he? |
| F02 | 0.453 | answer | answer | What about a cubicle? |
| F05 | 0.423 | answer | answer | How long do we keep lost property? |
| F04 | 0.317 | not_covered | not_covered | Is there a dishwasher in there? |
| F06 | 0.312 | route | not_covered | He cancelled 2 hours before but says it was an emergency. Can we let it go? |
| F01 | 0.261 | answer | not_covered | And for the whole day? |

## Follow-up rewrites

Earlier turn → follow-up → the question actually searched. If a row fails, compare the rewrite with the expected rules to see whether the rewrite or the answer went wrong.

| ID | Result | Earlier question | Follow-up | Rewritten (searched) | Rewrite | RR |
|---|---|---|---|---|---|---|
| F01 | FAIL | How much is the Boardroom per hour? | And for the whole day? | And for the whole day? | fell back (0.00s) | 0.00 |
| F02 | PASS | Do private office clients get meeting room hours included? | What about a cubicle? | What about a cubicle? | fell back (0.10s) | 1.00 |
| F03 | PASS | A client's balance is 10 days overdue, what do I send? | He's asking if he can split it over three months instead. Can he? | He's asking if he can split it over three months instead. Can he? | fell back (0.00s) | 1.00 |
| F04 | PASS | Can members use the kitchen? | Is there a dishwasher in there? | Is there a dishwasher in there? | fell back (0.00s) | — |
| F05 | PASS | How much is a Flex Desk membership? | How long do we keep lost property? | How long do we keep lost property? | fell back (0.00s) | 1.00 |
| F06 | FAIL | Can a client cancel a meeting room booking? | He cancelled 2 hours before but says it was an emergency. Can we let it go? | He cancelled 2 hours before but says it was an emergency. Can we let it go? | fell back (0.00s) | 1.00 |

## Failed questions (2)

- **F01** (followup) And for the whole day?
  - searched as: And for the whole day? (fell back)
  - behaviour: expected answer, got not_covered
  - missing citation(s): CO-3.5
  - facts: not checked, the assistant refused (no answer to grade)
- **F06** (followup) He cancelled 2 hours before but says it was an emergency. Can we let it go?
  - searched as: He cancelled 2 hours before but says it was an emergency. Can we let it go? (fell back)
  - behaviour: expected route, got not_covered
  - missing citation(s): MR-1.4|AP-1.1
  - facts: not checked, the assistant refused (no answer to grade)
