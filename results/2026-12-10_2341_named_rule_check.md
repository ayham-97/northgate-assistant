# Named-rule check — 2026-12-10 23:41

`hybrid_search_v4`, vector weight 1.0, top 5 after reranking the fused top 40 with `rerank-3-lite`. Passed 9/9: the named rule must be ranked 1st. Vector rank "—" = outside the vector top 20 (found by the keyword search only).

| Question | Named rule | Keyword weight | 1st returned | Pass | Vector rank | Keyword rank | Returned |
|---|---|---|---|---|---|---|---|
| What does BI-3.2 say? | BI-3.2 | 1.0 | BI-3.2 | yes | 3 | 1 | BI-3.2, BI-3.1, BI-2.4, BI-2.1, BI-2.2 |
| What does BI-3.2 say? | BI-3.2 | 0.5 | BI-3.2 | yes | 3 | 1 | BI-3.2, BI-3.1, BI-2.4, BI-2.1, BI-2.2 |
| What does BI-3.2 say? | BI-3.2 | 0.25 | BI-3.2 | yes | 3 | 1 | BI-3.2, BI-3.1, BI-2.4, BI-2.1, BI-2.2 |
| Explain RN-1.5 | RN-1.5 | 1.0 | RN-1.5 | yes | 3 | 1 | RN-1.5, AP-1.1, RN-1.2, RN-1.4, TE-1.5 |
| Explain RN-1.5 | RN-1.5 | 0.5 | RN-1.5 | yes | 3 | 1 | RN-1.5, AP-1.1, RN-1.2, RN-1.4, TE-1.5 |
| Explain RN-1.5 | RN-1.5 | 0.25 | RN-1.5 | yes | 3 | 1 | RN-1.5, AP-1.1, RN-1.2, RN-1.4, TE-1.5 |
| Is MR-1.4 about cancellations? | MR-1.4 | 1.0 | MR-1.4 | yes | 1 | 1 | MR-1.4, AP-1.1, MR-1.5, MR-1.1, AP-1.2 |
| Is MR-1.4 about cancellations? | MR-1.4 | 0.5 | MR-1.4 | yes | 1 | 1 | MR-1.4, AP-1.1, MR-1.5, MR-1.1, AP-1.2 |
| Is MR-1.4 about cancellations? | MR-1.4 | 0.25 | MR-1.4 | yes | 1 | 1 | MR-1.4, AP-1.1, MR-1.5, MR-1.1, AP-1.2 |
