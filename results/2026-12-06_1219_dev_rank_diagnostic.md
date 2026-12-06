# Rank diagnostic: dev set — 2026-12-06 12:19

Hybrid search as live: 20 candidates per search (vector, keyword), merged with RRF (k = 60); the top 5 fused go to the answer. Questions searched as typed (first question of a chat). Listed: every answerable question where an expected rule is not ranked 1st. Ranks are 1-based; — = not in that search's top 20. A rule outside the candidates shows its rank among all rules instead ("all:"). Read-only diagnostic, no code changes.

## D02 — If the invoice went out on the 1st, when is the client's payment due?

Expected: BI-1.2 · candidates in the fused list: 27

| Rule | Vector rank | Keyword rank | Fused rank | Cosine | In top 5 | Lost to (fused rank: rule, vec/kw, cos) |
|---|---|---|---|---|---|---|
| BI-1.2 | 1 | 4 | 2 | 0.612 | yes | 1: BI-2.1 (2/1, 0.518) |

## D09 — The client finally got their ADGM licence, what do I do now?

Expected: ON-1.5; ON-1.6 · candidates in the fused list: 26

| Rule | Vector rank | Keyword rank | Fused rank | Cosine | In top 5 | Lost to (fused rank: rule, vec/kw, cos) |
|---|---|---|---|---|---|---|
| ON-1.5 | 1 | 1 | 1 | 0.568 | yes | — |
| ON-1.6 | 3 | 9 | 4 | 0.394 | yes | 1: ON-1.5 (1/1, 0.568), 2: SL-1.4 (2/2, 0.454), 3: TE-1.6 (4/6, 0.362) |

## D11 — Client is asking us to waive the late fee this month. Can I?

Expected: BI-2.2; AP-1.1 · candidates in the fused list: 31

| Rule | Vector rank | Keyword rank | Fused rank | Cosine | In top 5 | Lost to (fused rank: rule, vec/kw, cos) |
|---|---|---|---|---|---|---|
| BI-2.2 | 1 | 1 | 1 | 0.528 | yes | — |
| AP-1.1 | 2 | 3 | 2 | 0.519 | yes | 1: BI-2.2 (1/1, 0.528) |

## D12 — A coworking member wants 24/7 access as a special arrangement. Can we do that?

Expected: CO-3.3; CO-5.2|AP-1.4 · candidates in the fused list: 29

| Rule | Vector rank | Keyword rank | Fused rank | Cosine | In top 5 | Lost to (fused rank: rule, vec/kw, cos) |
|---|---|---|---|---|---|---|
| CO-3.3 | 3 | 3 | 4 | 0.473 | yes | 1: CO-1.3 (2/1, 0.522), 2: FA-1.3 (1/4, 0.553), 3: FD-1.3 (4/2, 0.441) |
| CO-5.2 | all: 29 | all: 34 | not a candidate | 0.308 | no | 1: CO-1.3 (2/1, 0.522), 2: FA-1.3 (1/4, 0.553), 3: FD-1.3 (4/2, 0.441), 4: CO-3.3 (3/3, 0.473), 5: CO-3.1 (9/7, 0.391) |
| AP-1.4 | 20 | — | 28 | 0.341 | no | 1: CO-1.3 (2/1, 0.522), 2: FA-1.3 (1/4, 0.553), 3: FD-1.3 (4/2, 0.441), 4: CO-3.3 (3/3, 0.473), 5: CO-3.1 (9/7, 0.391) |

## D18 — Someone who isn't a member wants Meeting Room 2 for 3 hours tomorrow. How much, and when do they pay?

Expected: CO-3.5; MR-1.1 · candidates in the fused list: 28

| Rule | Vector rank | Keyword rank | Fused rank | Cosine | In top 5 | Lost to (fused rank: rule, vec/kw, cos) |
|---|---|---|---|---|---|---|
| CO-3.5 | 2 | 1 | 2 | 0.545 | yes | 1: MR-1.1 (1/2, 0.552) |
| MR-1.1 | 1 | 2 | 1 | 0.552 | yes | — |

## D20 — An Executive Office client has used 6 hours of meeting rooms this month. How do we bill that?

Expected: CO-3.1; MR-1.1 · candidates in the fused list: 31

| Rule | Vector rank | Keyword rank | Fused rank | Cosine | In top 5 | Lost to (fused rank: rule, vec/kw, cos) |
|---|---|---|---|---|---|---|
| CO-3.1 | 3 | 3 | 4 | 0.518 | yes | 1: CO-3.5 (2/1, 0.569), 2: MR-1.1 (1/4, 0.583), 3: CO-3.2 (4/2, 0.506) |
| MR-1.1 | 1 | 4 | 2 | 0.583 | yes | 1: CO-3.5 (2/1, 0.569) |

## D23 — Client wants to renew for three years and keep today's price the whole time. Can we agree to that?

Expected: RN-1.3 · candidates in the fused list: 31

| Rule | Vector rank | Keyword rank | Fused rank | Cosine | In top 5 | Lost to (fused rank: rule, vec/kw, cos) |
|---|---|---|---|---|---|---|
| RN-1.3 | 1 | 11 | 4 | 0.505 | yes | 1: RN-1.6 (2/1, 0.476), 2: RN-1.2 (4/2, 0.462), 3: RN-1.4 (3/3, 0.465) |

## D24 — Client says he'll renew if we take 10% off his outgoings. Is that possible?

Expected: RN-1.5 · candidates in the fused list: 31

| Rule | Vector rank | Keyword rank | Fused rank | Cosine | In top 5 | Lost to (fused rank: rule, vec/kw, cos) |
|---|---|---|---|---|---|---|
| RN-1.5 | 2 | — | 10 | 0.351 | no | 1: RN-1.6 (5/1, 0.310), 2: RN-1.2 (3/4, 0.349), 3: RN-1.4 (1/9, 0.421), 4: RN-1.1 (12/6, 0.270), 5: TE-1.1 (16/3, 0.241) |

## D25 — A client is leaving at the end of his lease. When does he get his deposit back?

Expected: TE-1.6|BI-1.3 · candidates in the fused list: 25

| Rule | Vector rank | Keyword rank | Fused rank | Cosine | In top 5 | Lost to (fused rank: rule, vec/kw, cos) |
|---|---|---|---|---|---|---|
| TE-1.6 | 1 | 7 | 3 | 0.568 | yes | 1: TE-1.2 (3/1, 0.520), 2: BI-1.3 (2/2, 0.533) |
| BI-1.3 | 2 | 2 | 2 | 0.533 | yes | 1: TE-1.2 (3/1, 0.520) |
