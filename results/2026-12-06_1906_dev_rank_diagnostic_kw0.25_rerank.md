# Rank diagnostic: dev set — 2026-12-06 19:06

Hybrid search as live (`hybrid_search_v3`, vector weight 1.0, keyword weight 0.25, then the fused top 20 reranked with `rerank-3-lite`; "Rerank rank" is the final position (named rules first), the one used): 20 candidates per search (vector, keyword), merged with RRF (k = 60); the top 5 fused go to the answer. Questions searched as typed (first question of a chat). Listed: every answerable question where an expected rule is not ranked 1st. Ranks are 1-based; — = not in that search's top 20. A rule outside the candidates shows its rank among all rules instead ("all:"). Read-only diagnostic, no code changes.

## D08 — A flex member wants to sit at an empty dedicated desk, is that ok?

Expected: CO-3.3 · candidates in the fused list: 29

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.3 | 1 | 2 | 1 | 2 | 0.551 | 0.447 | yes | 1: CO-3.2 (3/1/2, 0.416) |

## D09 — The client finally got their ADGM licence, what do I do now?

Expected: ON-1.5; ON-1.6 · candidates in the fused list: 25

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| ON-1.5 | 1 | 1 | 1 | 1 | 0.771 | 0.564 | yes | — |
| ON-1.6 | 3 | 9 | 3 | 2 | 0.714 | 0.398 | yes | 1: ON-1.5 (1/1/1, 0.564) |

## D11 — Client is asking us to waive the late fee this month. Can I?

Expected: BI-2.2; AP-1.1 · candidates in the fused list: 31

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| BI-2.2 | 1 | 1 | 1 | 2 | 0.775 | 0.529 | yes | 1: AP-1.1 (2/3/2, 0.511) |
| AP-1.1 | 2 | 3 | 2 | 1 | 0.796 | 0.511 | yes | — |

## D12 — A coworking member wants 24/7 access as a special arrangement. Can we do that?

Expected: CO-3.3; CO-5.2|AP-1.4 · candidates in the fused list: 28

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.3 | 3 | 3 | 3 | 1 | 0.820 | 0.477 | yes | — |
| CO-5.2 | all: 30 | all: 39 | not a candidate | — | — | 0.307 | no | 1: CO-3.3 (3/3/3, 0.477), 2: CO-1.3 (2/1/2, 0.520), 3: FA-1.3 (1/5/1, 0.542), 4: CO-3.2 (5/11/5, 0.412), 5: FD-1.3 (4/2/4, 0.447) |
| AP-1.4 | 19 | — | 19 | 8 | 0.544 | 0.344 | no | 1: CO-3.3 (3/3/3, 0.477), 2: CO-1.3 (2/1/2, 0.520), 3: FA-1.3 (1/5/1, 0.542), 4: CO-3.2 (5/11/5, 0.412), 5: FD-1.3 (4/2/4, 0.447) |

## D18 — Someone who isn't a member wants Meeting Room 2 for 3 hours tomorrow. How much, and when do they pay?

Expected: CO-3.5; MR-1.1 · candidates in the fused list: 28

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.5 | 2 | 1 | 2 | 2 | 0.761 | 0.538 | yes | 1: MR-1.1 (1/3/1, 0.547) |
| MR-1.1 | 1 | 3 | 1 | 1 | 0.765 | 0.547 | yes | — |

## D20 — An Executive Office client has used 6 hours of meeting rooms this month. How do we bill that?

Expected: CO-3.1; MR-1.1 · candidates in the fused list: 30

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| CO-3.1 | 3 | 3 | 3 | 2 | 0.696 | 0.510 | yes | 1: CO-3.5 (2/1/2, 0.569) |
| MR-1.1 | 1 | 4 | 1 | 4 | 0.660 | 0.586 | yes | 1: CO-3.5 (2/1/2, 0.569), 2: CO-3.1 (3/3/3, 0.510), 3: CO-3.2 (4/2/4, 0.485) |

## D24 — Client says he'll renew if we take 10% off his outgoings. Is that possible?

Expected: RN-1.5; RN-1.4|CO-5.2 · candidates in the fused list: 31

| Rule | Vector rank | Keyword rank | Fused rank | Rerank rank | Rerank score | Cosine | In top 5 | Lost to (final rank: rule, vec/kw/fused, cos) |
|---|---|---|---|---|---|---|---|---|
| RN-1.5 | 3 | — | 10 | 1 | 0.810 | 0.346 | yes | — |
| RN-1.4 | 1 | 11 | 2 | 5 | 0.564 | 0.373 | yes | 1: RN-1.5 (3/—/10, 0.346), 2: SL-1.3 (11/—/15, 0.265), 3: CO-5.2 (18/—/18, 0.221), 4: RN-1.2 (2/3/1, 0.351) |
| CO-5.2 | 18 | — | 18 | 3 | 0.629 | 0.221 | yes | 1: RN-1.5 (3/—/10, 0.346), 2: SL-1.3 (11/—/15, 0.265) |
