# Eval: calibration set — 2026-12-05 18:24

- **Overall pass rate:** 7/8 (88%)
  - not_covered: 7/8 (88%)
- **Pipeline errors** (counted as failures, no result): 1 — C01
- **Correct-refusal rate** (not_covered questions refused): 7/8 (88%)
- **Average cost per question:** $0.00000 pipeline (+ $0.00000 grading)

| Stage | p50 | p95 | n |
|---|---|---|---|
| rewrite | 0.00s | 0.00s | 7 |
| search | 1.27s | 28.37s | 7 |
| answer | — | — | 0 |
| total | 1.28s | 28.37s | 7 |

Rewrite is skipped on a chat's first question, so it is ~0 here. Search = query embedding + hybrid search, including any wait after a Voyage rate limit. Answer = the Haiku call (not made for not_covered).

## Best raw similarity (cut-off = 0.4)

| ID | Similarity | Expected | Got | Question |
|---|---|---|---|---|
| C02 | 0.400 | not_covered | not_covered | When is the company holiday party? |
| C08 | 0.389 | not_covered | not_covered | Who owns Harbour Point Tower? |
| C05 | 0.377 | not_covered | not_covered | Can a client get a refund on a café order? |
| C06 | 0.349 | not_covered | not_covered | Can I take my lunch break at 3pm? |
| C03 | 0.343 | not_covered | not_covered | Can clients park bikes inside the centre? |
| C04 | 0.318 | not_covered | not_covered | Is there a prayer room? |
| C07 | 0.295 | not_covered | not_covered | Do we sell gift vouchers? |
| C01 | — | not_covered | error | Do we offer mail forwarding to another country? |

## Failed questions (1)

- **C01** (not_covered) Do we offer mail forwarding to another country?
  - pipeline error: APIConnectionError: Error communicating with VoyageAI: HTTPSConnectionPool(host='api.voyageai.com', port=443): Max retries exceeded with url: /v1/embeddings (Caused by NameResolutionError("HTTPSConnection(host='api.voyageai.com', port=443): Failed to resolve 'api.voyageai.com' ([Errno 8] nodename nor servname provided, or not known)"))
