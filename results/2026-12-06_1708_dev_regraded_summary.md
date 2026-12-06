# Eval: dev set — 2026-12-06 17:08

> **Note:** Re-graded 2026-12-06_1708_dev.json against the current dev set (re-graded: D24 (pass); answers not re-run). Experiment 3 with D24 relabelled route (dev set label correction).

- **Overall pass rate:** 30/30 (100%)
  - direct: 10/10 (100%)
  - connected: 10/10 (100%)
  - route: 4/4 (100%)
  - not_covered: 6/6 (100%)
- **Correct-refusal rate** (not_covered questions refused): 6/6 (100%)
- **Wrongly refused** (covered questions answered as not_covered): 0/24
- **Retrieval hit rate** (all expected rules in top 5): 23/24 (96%) · **MRR** (first expected rule's rank; 0 if missing): 0.938
  - direct: hit 10/10 (100%) · MRR 0.950
  - connected: hit 10/10 (100%) · MRR 0.900
  - route: hit 3/4 (75%) · MRR 1.000
- **Rerank (rerank-3-lite):** 26/30 questions reranked, 4038 tokens and $0.000081 per reranked question (list price; included in the pipeline cost below)
- **Average cost per question:** $0.00054 pipeline (+ $0.00275 grading)
- **Voyage rate-limit waits:** 0/30 questions, 0s in total

| Stage | p50 | p95 | n |
|---|---|---|---|
| rewrite | 0.00s | 0.00s | 30 |
| retrieval (excl. rate-limit waits) | 0.87s | 2.96s | 30 |
| retrieval (incl. rate-limit waits) | 0.87s | 2.96s | 30 |
| rerank | 0.48s | 0.92s | 26 |
| answer | 2.03s | 3.02s | 26 |
| **total (excl. rate-limit waits)** | 3.69s | 6.51s | 30 |
| total (incl. rate-limit waits) | 3.69s | 6.51s | 30 |

Rewrite runs only on follow-ups (it is ~0 for a chat's first question). Retrieval = query embedding + hybrid search. Rerank = the Voyage rerank call (not made for not_covered; not in retrieval). A rate-limit wait is the time from a rate-limited Voyage request to the next attempt; the "excl." rows subtract it. Answer = the Haiku call (not made for not_covered). The Phase 6 keep rule uses total p95 excl. rate-limit waits.

## Best raw similarity (cut-off = 0.4)

| ID | Similarity | Expected | Got | Question |
|---|---|---|---|---|
| D10 | 0.620 | answer | answer | Client confirmed he's renewing. What are the steps? |
| D02 | 0.611 | answer | answer | If the invoice went out on the 1st, when is the client's payment due? |
| D26 | 0.600 | answer | answer | A client's lease ended yesterday but he's still in his office. What happens now? |
| D16 | 0.592 | answer | answer | A client wants lunch and a coffee break for 12 people at his workshop. How much is the catering, and what do I need from him and by when? |
| D20 | 0.583 | answer | answer | An Executive Office client has used 6 hours of meeting rooms this month. How do we bill that? |
| D07 | 0.582 | answer | answer | Client signed the lease today but hasn't paid yet. Can I send it for countersigning? |
| D04 | 0.581 | answer | answer | Someone dropped off a parcel for a client who doesn't have an office. What do I do with it? |
| D09 | 0.568 | answer | answer | The client finally got their ADGM licence, what do I do now? |
| D25 | 0.568 | answer | answer | A client is leaving at the end of his lease. When does he get his deposit back? |
| D01 | 0.557 | answer | answer | A client is asking what's included with the dedicated desk |
| D12 | 0.553 | route | route | A coworking member wants 24/7 access as a special arrangement. Can we do that? |
| D18 | 0.553 | answer | answer | Someone who isn't a member wants Meeting Room 2 for 3 hours tomorrow. How much, and when do they pay? |
| D11 | 0.528 | route | route | Client is asking us to waive the late fee this month. Can I? |
| D22 | 0.507 | answer | answer | A client cancelled his room booking 10 hours before it started. Do we still charge him? |
| D23 | 0.505 | route | route | Client wants to renew for three years and keep today's price the whole time. Can we agree to that? |
| D17 | 0.499 | answer | answer | Only 4 people are coming to a client's meeting and he wants coffee breaks. What can we offer? |
| D21 | 0.488 | answer | answer | An agent referred a client who just signed a dedicated desk at AED 4,000 a month. How much commission does the agent get, and when? |
| D05 | 0.485 | answer | answer | How long can the food stay out at an event? |
| D27 | 0.482 | route | route | A new client doesn't want to send his shareholder's passport copy and offered a different document instead. Can I accept it? |
| D30 | 0.475 | not_covered | not_covered | What's the Wi-Fi speed in the private offices? |
| D03 | 0.467 | answer | answer | How do I call a client's mobile from the desk phone? |
| D19 | 0.460 | answer | answer | A client needs a room for 8 people. Which one should I book? |
| D08 | 0.459 | answer | answer | A flex member wants to sit at an empty dedicated desk, is that ok? |
| D13 | 0.449 | not_covered | not_covered | Can a client bring their dog to the office? |
| D06 | 0.428 | answer | answer | A washroom tap is broken, who handles that? |
| D24 | 0.421 | route | route | Client says he'll renew if we take 10% off his outgoings. Is that possible? |
| D28 | 0.371 | not_covered | not_covered | Does the event space have microphones and speakers? |
| D15 | 0.359 | not_covered | not_covered | Do we have a dress code for staff? |
| D14 | 0.333 | not_covered | not_covered | Is the office assistant's errand service free for clients? |
| D29 | 0.332 | not_covered | not_covered | Can a client paint his office walls a different colour? |

## Failed questions (0)

None.
