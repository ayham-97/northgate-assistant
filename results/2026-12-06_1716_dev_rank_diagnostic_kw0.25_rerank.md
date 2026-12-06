# Rank diagnostic: dev set — 2026-12-06 17:16

Hybrid search as live (`hybrid_search_v2`, vector weight 1.0, keyword weight 0.25, then the fused top 20 reranked with `rerank-3-lite`; "Rerank rank" is the final position (named rules first), the one used): 20 candidates per search (vector, keyword), merged with RRF (k = 60); the top 5 fused go to the answer. Questions searched as typed (first question of a chat). Listed: every answerable question where an expected rule is not ranked 1st. Ranks are 1-based; — = not in that search's top 20. A rule outside the candidates shows its rank among all rules instead ("all:"). Read-only diagnostic, no code changes.

## D06 — A washroom tap is broken, who handles that?

Expected: CO-2.3 · candidates in the fused list: 25

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-2.3 | 2 | 2 | 2 | 2 | 0.744 | 0.356 | yes | 1: FA-1.1 (1/4/1, 0.428) |

## D08 — A flex member wants to sit at an empty dedicated desk, is that ok?

Expected: CO-3.3 · candidates in the fused list: 29

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.3 | 1 | 3 | 1 | 2 | 0.543 | 0.459 | yes | 1: CO-3.2 (3/1/2, 0.420) |

## D09 — The client finally got their ADGM licence, what do I do now?

Expected: ON-1.5; ON-1.6 · candidates in the fused list: 26

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| ON-1.5 | 1 | 1 | 1 | 1 | 0.777 | 0.568 | yes | — |
| ON-1.6 | 3 | 9 | 3 | 2 | 0.699 | 0.394 | yes | 1: ON-1.5 (1/1/1, 0.568) |

## D11 — Client is asking us to waive the late fee this month. Can I?

Expected: BI-2.2; AP-1.1 · candidates in the fused list: 31

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| BI-2.2 | 1 | 1 | 1 | 2 | 0.771 | 0.528 | yes | 1: AP-1.1 (2/3/2, 0.519) |
| AP-1.1 | 2 | 3 | 2 | 1 | 0.814 | 0.519 | yes | — |

## D12 — A coworking member wants 24/7 access as a special arrangement. Can we do that?

Expected: CO-3.3; CO-5.2|AP-1.4 · candidates in the fused list: 29

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.3 | 3 | 3 | 3 | 1 | 0.819 | 0.473 | yes | — |
| CO-5.2 | all: 29 | all: 34 | not a candidate | — | — | 0.308 | no | 1: CO-3.3 (3/3/3, 0.473), 2: CO-1.3 (2/1/2, 0.522), 3: FA-1.3 (1/4/1, 0.553), 4: CO-3.2 (6/12/5, 0.414), 5: FD-1.3 (4/2/4, 0.441) |
| AP-1.4 | 20 | — | 20 | 8 | 0.542 | 0.341 | no | 1: CO-3.3 (3/3/3, 0.473), 2: CO-1.3 (2/1/2, 0.522), 3: FA-1.3 (1/4/1, 0.553), 4: CO-3.2 (6/12/5, 0.414), 5: FD-1.3 (4/2/4, 0.441) |

## D18 — Someone who isn't a member wants Meeting Room 2 for 3 hours tomorrow. How much, and when do they pay?

Expected: CO-3.5; MR-1.1 · candidates in the fused list: 28

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.5 | 2 | 1 | 2 | 2 | 0.773 | 0.545 | yes | 1: MR-1.1 (1/2/1, 0.553) |
| MR-1.1 | 1 | 2 | 1 | 1 | 0.781 | 0.553 | yes | — |

## D20 — An Executive Office client has used 6 hours of meeting rooms this month. How do we bill that?

Expected: CO-3.1; MR-1.1 · candidates in the fused list: 31

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.1 | 3 | 3 | 3 | 2 | 0.688 | 0.518 | yes | 1: CO-3.5 (2/1/2, 0.569) |
| MR-1.1 | 1 | 4 | 1 | 3 | 0.670 | 0.583 | yes | 1: CO-3.5 (2/1/2, 0.569), 2: CO-3.1 (3/3/3, 0.518) |
