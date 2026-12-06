# Rank diagnostic: dev set — 2026-12-06 19:19

Hybrid search as live (`hybrid_search_v3`, vector weight 1.0, keyword weight 0.25, then the fused top 20 reranked with `rerank-3-lite`; "Rerank rank" is the final position (named rules first), the one used): 20 candidates per search (vector, keyword), merged with RRF (k = 60); the top 5 fused go to the answer. Questions searched as typed (first question of a chat). Listed: every answerable question where an expected rule is not ranked 1st. Ranks are 1-based; — = not in that search's top 20. A rule outside the candidates shows its rank among all rules instead ("all:"). Read-only diagnostic, no code changes.

## D08 — A flex member wants to sit at an empty dedicated desk, is that ok?

Expected: CO-3.3 · candidates in the fused list: 30

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.3 | 1 | 2 | 1 | 2 | 0.551 | 0.445 | yes | 1: CO-3.2 (4/1/2, 0.415) |

## D09 — The client finally got their ADGM licence, what do I do now?

Expected: ON-1.5; ON-1.6 · candidates in the fused list: 26

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| ON-1.5 | 1 | 1 | 1 | 1 | 0.771 | 0.570 | yes | — |
| ON-1.6 | 3 | 9 | 3 | 2 | 0.714 | 0.409 | yes | 1: ON-1.5 (1/1/1, 0.570) |

## D11 — Client is asking us to waive the late fee this month. Can I?

Expected: BI-2.2; AP-1.1 · candidates in the fused list: 31

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| BI-2.2 | 1 | 1 | 1 | 2 | 0.775 | 0.548 | yes | 1: AP-1.1 (2/2/2, 0.544) |
| AP-1.1 | 2 | 2 | 2 | 1 | 0.796 | 0.544 | yes | — |

## D12 — A coworking member wants 24/7 access as a special arrangement. Can we do that?

Expected: CO-3.3; CO-5.2|AP-1.4 · candidates in the fused list: 29

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.3 | 3 | 2 | 3 | 1 | 0.820 | 0.481 | yes | — |
| CO-5.2 | all: 33 | all: 42 | not a candidate | — | — | 0.305 | no | 1: CO-3.3 (3/2/3, 0.481), 2: CO-1.3 (2/1/1, 0.534), 3: FA-1.3 (1/6/2, 0.558), 4: CO-3.2 (7/10/6, 0.416), 5: FD-1.3 (4/3/4, 0.454) |
| AP-1.4 | 19 | — | 19 | 8 | 0.545 | 0.349 | no | 1: CO-3.3 (3/2/3, 0.481), 2: CO-1.3 (2/1/1, 0.534), 3: FA-1.3 (1/6/2, 0.558), 4: CO-3.2 (7/10/6, 0.416), 5: FD-1.3 (4/3/4, 0.454) |

## D18 — Someone who isn't a member wants Meeting Room 2 for 3 hours tomorrow. How much, and when do they pay?

Expected: CO-3.5; MR-1.1 · candidates in the fused list: 27

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.5 | 2 | 1 | 2 | 2 | 0.761 | 0.536 | yes | 1: MR-1.1 (1/2/1, 0.558) |
| MR-1.1 | 1 | 2 | 1 | 1 | 0.766 | 0.558 | yes | — |

## D20 — An Executive Office client has used 6 hours of meeting rooms this month. How do we bill that?

Expected: CO-3.1; MR-1.1 · candidates in the fused list: 30

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.1 | 3 | 3 | 3 | 2 | 0.695 | 0.507 | yes | 1: CO-3.5 (1/1/1, 0.582) |
| MR-1.1 | 2 | 4 | 2 | 4 | 0.659 | 0.581 | yes | 1: CO-3.5 (1/1/1, 0.582), 2: CO-3.1 (3/3/3, 0.507), 3: CO-3.2 (4/2/4, 0.502) |

## D24 — Client says he'll renew if we take 10% off his outgoings. Is that possible?

Expected: RN-1.5; RN-1.4|CO-5.2 · candidates in the fused list: 30

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| RN-1.5 | 2 | — | 11 | 1 | 0.810 | 0.386 | yes | — |
| RN-1.4 | 1 | 11 | 1 | 6 | 0.564 | 0.419 | no | 1: RN-1.5 (2/—/11, 0.386), 2: SL-1.3 (7/—/14, 0.310), 3: CO-5.2 (15/—/17, 0.256), 4: AP-1.4 (20/—/20, 0.229), 5: RN-1.2 (4/3/2, 0.362) |
| CO-5.2 | 15 | — | 17 | 3 | 0.628 | 0.256 | yes | 1: RN-1.5 (2/—/11, 0.386), 2: SL-1.3 (7/—/14, 0.310) |
