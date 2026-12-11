# Decisions log

Every tuning decision in this project, kept or dropped, with its numbers and the results
files they come from. Entries are in the order they happened (2026-12-05 to 2026-12-10).
The README has the short version.

Contents:

1. Before Phase 6: Phase 5 baseline, labelling fix, grading fix
2. Phase 6 baseline (30-question dev set) and follow-up baseline
3. Experiment 1: rewrite timeout and fallback (kept)
4. Experiment 2: weighted fusion (kept)
5. Experiment 3: reranker (kept)
6. Experiment 4: route definition (dropped)
7. Dev set label corrections
8. Experiment 5: contextual retrieval (kept, switched live)
9. Considered, not attempted
10. Known limitations
11. Phase 8: final test-set run (25/30)
12. Old tables dropped
13. Experiment 6: rerank gate for short questions ((b) kept as an exception, (a) dropped)

## Before Phase 6 (2026-12-05)

- **Phase 5 baseline** (15-question dev set, cut-off 0.4, nothing tuned):
  `results/2026-12-05_1758_dev`: dev 11/15 (73%); calibration
  (`results/2026-12-05_1824_calibration`) 7/8. One question per set hit a network error
  (D15, C01). Real failures: D10 labelled "route" (expected answer), D12 labelled "answer"
  though it escalates, D13 (dog) passed the cut-off at 0.449 and the model said "not
  covered" but labelled it "answer". Best raw similarity: covered questions 0.428–0.620,
  not-covered ≤ 0.400 except D13 (0.449), so no raw cut-off separates them cleanly.
  Retrieval hit 11/12.
- **Labelling fix** (prompt and reply schema in `rag/answer.py`): the model can return
  "not_covered" when the retrieved rules don't answer the question; the label must match
  the answer's bottom line (escalate / get approval → "route"); "route" = staff asking
  whether they can do or agree to something that is someone else's decision, while
  explaining a process that contains an approval step is "answer". Dev
  `results/2026-12-05_1859_dev`: **14/15** (was 11/15), correct refusals 3/3, no wrong
  refusals. Only failure: D12 escalates correctly but doesn't cite AP-1.4.
- **Grading fix** (owner's decision: escalations are not forced to cite a specific
  escalation rule): `expected_rule_ids` accepts alternatives "A|B". Only D12 changed, to
  "CO-3.3; CO-5.2|AP-1.4". Dev `results/2026-12-05_1922_dev`: 15/15 (no assistant
  change; D12 happened to cite both IDs, so part of the gain is run-to-run variation).

## Phase 6 keep rule

Keep rule (also in CLAUDE.md): kept if, averaged over two dev runs, (a) the 30-question
dev pass rate doesn't drop, (b) it improves retrieval hit rate or MRR, or fixes D24 — or it
reduces latency or cost with no quality loss — and (c) total p95 latency excluding
rate-limit waits rises by at most 1 s (unless quality improves and p95 stays under 8 s).
The "Applies when" removal is kept if quality holds steady. An experiment must also not
lower the follow-up pass rate (`eval/followup_set.csv`, reported separately).

Experiments were judged on the dev set (30 questions from 2026-12-06) and the follow-up
set only. The frozen test set was run once, at the end (see Phase 8).

## Phase 6 baseline (2026-12-06, no assistant change)

Runs: `results/2026-12-06_0030_dev`, `_0040_dev` (before MRR / clean latency existed;
MRR recomputed from their saved retrievals) and `_0129_dev` ("Phase 6 baseline v2").

| | 0030 | 0040 | 0129 (v2) |
|---|---|---|---|
| Pass rate | 29/30 | 29/30 | 29/30 |
| D01–D15 / D16–D30 | 15 / 14 | 15 / 14 | 15 / 14 |
| Retrieval hit | 22/24 | 22/24 | 22/24 |
| MRR | 0.833 | 0.833 | 0.833 |
| Total p95 excl. rate-limit waits | 5.14 s | ≈ 5.0 s (estimate) | 6.14 s |
| Rate-limit waits | none | 20/30 questions | none |
| Pipeline cost / question | $0.00047 | $0.00047 | $0.00047 |

- Per category (all three runs): direct 10/10, connected 9/10, route 4/4, not_covered 6/6.
  Retrieval by category (v2): direct hit 10/10, MRR 0.900; connected 9/10, 0.850;
  route 3/4, 0.625.
- Only failure, every run: D24 (outgoings discount). RN-1.5 ("discounts apply to rent
  only") is not retrieved, so the answer escalates to the Centre Manager, is labelled
  "route", and never says "rent only". D24 was labelled "answer" at this point (relabelled
  "route" later, see "Dev set label corrections"); the handbook is not changed to fix it.
- Retrieval misses: D12 (CO-5.2 / AP-1.4 not retrieved; question still passes) and D24.
  Below rank 1: D02, D20, D25 at rank 2; D12, D23 at rank 4.
- Reference for comparisons: pass 29/30, hit 22/24, MRR 0.833, total p95 excl. waits
  ≈ 5.6 s (mean of the two measured clean runs, 0030 and 0129).
- Run 0040 started straight after 0030 and stayed rate-limited for most of the run; the
  eval now pauses 60 s after the previous run and reports latency without the waits.

## Follow-up baseline (2026-12-06, no assistant change)

`eval/followup_set.csv`: 6 questions, each asked after one earlier turn passed as chat
history, so the follow-up rewrite runs for real. Runs: `results/2026-12-06_0144_followup`
and `_0147_followup`. Not part of the 30-question dev pass rate.

| | 0144 | 0147 | Average |
|---|---|---|---|
| Pass rate | 6/6 | 5/6 | 5.5/6 (92%) |
| Retrieval hit | 5/5 | 4/5 | 4.5/5 |
| MRR | 0.800 | 0.500 | 0.650 |
| Rewrite p50 / p95 | 1.20 s / 1.42 s | 1.25 s / 1.45 s | |
| Total p50 / p95 excl. rate-limit waits | 4.49 s / 7.24 s | 4.64 s / 5.70 s | p95 6.47 s |
| Pipeline cost / question (incl. rewrite) | $0.00055 | $0.00047 | |

- Rewrites were good every time they arrived, e.g. F01 "And for the whole day?" →
  "What is the rate for the Boardroom (20 people) for a whole day?"; F05 (topic change)
  → "How long does Northgate Workspace keep lost property?".
- Only failure: F01 in run 0147. The rewrite took longer than REWRITE_TIMEOUT_SECONDS
  (1.5 s), so "And for the whole day?" was searched as typed (similarity 0.261, below the
  cut-off) and refused. A rewrite problem, not an answer problem: in run 0144 the same
  rewrite took 1.44 s and passed. Rewrite p95 (≈ 1.45 s) sits right at the 1.5 s cap.
- Below rank 1: F02 (CO-3.5 above CO-3.2), F06 (MR-1.1 above MR-1.4), F03 in run 0147
  (BI-2.2 above BI-3.1).
- F04 (dishwasher) passed the cut-off at 0.507 after rewriting; the model said not covered.

## Experiment 1: rewrite timeout and fallback — KEPT (2026-12-06)

**Change:** `REWRITE_TIMEOUT_SECONDS` 1.5 s → 2.0 s (`rag/config.py`). When the rewrite
fails or times out, search the previous question and the follow-up joined
("How much is the Boardroom per hour? And for the whole day?") instead of the follow-up
alone (`standalone_question()` in `rag/answer.py`). The answer step still gets only the
question returned by that function, as before (it is never given the chat history).

**Step 1, rewrite timed alone** (`eval/measure_rewrite.py`: 5 × the 6 follow-up rows, no
Voyage, no answer, back to back): p50 1.03 s, p90 1.37 s, p95 1.39 s, max 1.53 s. Would
miss 1.5 s: 1/30; 2.0 s: 0/30; 2.5 s: 0/30; 3.0 s: 0/30 → 2.0 s (smallest of 2 / 2.5 / 3
missing ≤ 1). Inside the eval pipeline the rewrite is slower (p95 1.88–1.94 s), probably
because each question starts on an idle connection after the 21 s pacing; in run 1145 one
rewrite took 2.01 s and fell back (F02, and the joined fallback still passed).

**Forced fallback** (`run_eval.py followup --force-fallback`: every rewrite skipped):

| | OLD: follow-up alone (1137) | NEW: joined (1139) |
|---|---|---|
| Pass | 4/6 | 6/6 |
| Retrieval hit | 4/5 | 5/5 |
| MRR | 0.800 | 0.650 |
| Failures | F01 (sim 0.261), F06 (0.312) refused by the cut-off | none |

Joined queries keep the topic, so nothing is refused, but on a topic change the previous
question pulls in its own rules first (F05 "Flex Desk… lost property?" ranks FD-1.6 2nd;
F03 ranks BI-3.1 4th), hence the lower MRR among hits.

**Normal runs, new timeout + fallback** vs the follow-up baseline (averages of two runs):

| | Baseline (0144, 0147) | Experiment (1142, 1145) |
|---|---|---|
| Pass | 6/6, 5/6 → 92% | 6/6, 6/6 → 100% |
| Retrieval hit | 5/5, 4/5 → 4.5/5 | 5/5, 5/5 |
| MRR | 0.800, 0.500 → 0.650 | 0.800, 0.800 → 0.800 |
| Rewrite p50 / p95 | 1.20–1.25 s / 1.42–1.45 s | 1.27–1.31 s / 1.88–1.94 s |
| Total p95 excl. rate-limit waits | 7.24, 5.70 → 6.47 s | 7.12, 5.69 → 6.41 s |
| Rewrite fell back | 1/12 (fail) | 1/12 (passed via joined query) |
| Pipeline cost / question | $0.00051 | $0.00056 |

**Dev set:** not rerun. A first question has no history, so `standalone_question()`
returns it unchanged before any rewrite or fallback (`rag/answer.py`, `if not turns:
return question`), and the dev rows have no history columns, so the eval passes
`history=None`. The dev path is the same code as before; dev numbers stay at the
baseline (29/30, hit 22/24, MRR 0.833).

**Keep rule:** (a) dev pass rate unchanged, follow-up pass rate up (92% → 100%);
(b) follow-up retrieval hit (4.5 → 5/5) and MRR (0.650 → 0.800) improve; (c) follow-up
total p95 excl. waits 6.47 → 6.41 s, dev unchanged. → **Kept.** Cost: a follow-up can
now wait up to 0.5 s longer for a slow rewrite.

Note: the forced NEW run (1139) has total p95 12.1 s because its first question's search
took 8.4 s with no rate limit (a cold-connection or network blip); with 6 questions the
p95 is close to the slowest single question.

### Follow-up adjustment: timeout 2.0 s → 2.5 s (branch `exp/rewrite-timeout`, merged)

**Why the standalone timing was misleading:** `eval/measure_rewrite.py` fired its 30
calls back to back, so after the first one every call reused a warm connection to the
API. In the pipeline (and in the live app) each follow-up comes after a gap: 21 s of
eval pacing then, a visitor's reading time live. The rewrite is also the first API call
of the question, run in a background thread. So it often pays for a new connection, and
F01 (the first question of a process) also pays for starting the client. Alone: p95
1.39 s, max 1.53 s. In the pipeline: p95 1.88–1.94 s, one call 2.01 s. The 2.0 s pick
was based on the warm numbers.

**Run** `results/2026-12-06_1216_followup` (REWRITE_TIMEOUT_SECONDS 2.5, Voyage Tier 1,
0 rate-limit waits): 6/6, hit 5/5, MRR 0.800, all 6 rewritten (none fell back). Rewrite
p50 1.10 s / p95 2.04 s: F01 2.00 s and F06 2.05 s would have fallen back at 2.0 s. Total
p50 4.93 s / p95 11.37 s. The p95 is F01 alone (13.2 s: rewrite 2.0 s + search 6.8 s on
a cold start); the other five took 3.5–6.0 s. Kept: still 6/6, and the extra 0.5 s only
applies when a rewrite is slow, which is when it used to fall back.

## Experiment 2: weighted fusion — KEPT, keyword weight 0.25 (2026-12-06)

**Branch:** `exp/weighted-fusion` (merged). **Change:** a new Supabase function
`hybrid_search_v2` (`sql/005_hybrid_search_v2.sql`; the old `hybrid_search` is untouched
because the live app on main called it until the merge). Same searches as before, but each
list's RRF term is weighted: fused score = vector_weight / (60 + vector_rank) +
keyword_weight / (60 + keyword_rank). `rag/answer.py` calls the function named in
`config.HYBRID_SEARCH_FUNCTION` with `VECTOR_WEIGHT` 1.0 and `KEYWORD_WEIGHT` 0.25.

**Why:** the rank diagnostic (`results/2026-12-06_1219_dev_rank_diagnostic.md`) showed the
keyword list pushing down rules that vector search ranks 1st or 2nd (D02, D20, D23, D24,
D25). Postgres `ts_rank_cd` counts how many query words match (and how close together),
but doesn't weight rare words higher the way BM25 does (no inverse document frequency).
So common words like "client" or "renew", which appear in many rules, outweigh a rare,
specific word like "outgoings" that only the right rule contains.

**Named rule IDs:** v2 also carries the keyword search's "named" flag to the result and
orders by it first, so a rule whose ID is in the question ("Explain RN-1.5") is always
1st, whatever the weights (in `hybrid_search` it was only 1st in the keyword list). It
comes from the keyword search, so it is returned even outside the vector top 20.
Check (`eval/check_named_rules.py`, `results/2026-12-06_1609_named_rule_check.md`):
"What does BI-3.2 say?", "Explain RN-1.5", "Is MR-1.4 about cancellations?" at keyword
weight 1.0, 0.5 and 0.25 → named rule 1st in 9/9.
Equivalence: at weights 1.0 / 1.0, v2's full fused list matched `hybrid_search`'s exactly
for all 30 dev questions (rule order and scores).

**Dev set** (two runs per setting; no rate-limit waits in any run):

| | Baseline v2 (0129) | Keyword 0.5 (1610, 1613) | Keyword 0.25 (1619, 1621) |
|---|---|---|---|
| Pass | 29/30 | 29/30, 29/30 | 29/30, 29/30 |
| Retrieval hit | 22/24 | 22/24 | 22/24 |
| MRR | 0.833 | 0.837 | **0.889** |
| MRR direct / connected / route | 0.900 / 0.850 / 0.625 | 0.900 / 0.850 / 0.646 | 0.950 / 0.900 / 0.708 |
| Correct refusals / wrong refusals | 6/6 / 0 | 6/6 / 0 | 6/6 / 0 |
| Total p95 excl. waits | 6.14 s | 4.56, 3.98 → 4.27 s | 5.08, 6.66 → 5.87 s |
| Total p50 excl. waits | 3.58 s | 2.89, 3.03 s | 3.23, 3.08 s |
| Pipeline cost / question | $0.00047 | $0.00047 | $0.00047 |
| Failures | D24 | D24 | D24 |

Rank of the first expected rule in the top 5 (same in both runs of each setting):

| Q | Baseline | 0.5 | 0.25 |
|---|---|---|---|
| D02 | 2 | 2 | **1** |
| D06 | 1 | 2 | 2 |
| D12 | 4 | 3 | 3 |
| D20 | 2 | 2 | **1** |
| D23 | 4 | 4 | **2** |
| D25 | 2 | **1** | **1** |
| D24 | not retrieved | not retrieved | not retrieved |

D06 ("washroom tap is broken") is the one that got worse: CO-2.3 is 2nd by vector and 2nd
by keyword, FA-1.1 1st by vector; with equal weights the tie went to CO-2.3, with less
keyword weight FA-1.1 leads. Still in the top 5 and still passes. In D09 and D20 a second
expected rule also moved up (ON-1.6 4 → 3, CO-3.1 4 → 3; diagnostics
`..._1618_dev_rank_diagnostic_kw0.5.md`, `..._1627_dev_rank_diagnostic_kw0.25.md`).

**D24 still fails.** RN-1.5 is 2nd by vector but not in the keyword top 20 at all, so it
only scores 1 / 62; the rules above it are in both lists, so even a small keyword weight
keeps them ahead (fused 10th at all three settings). At 0.25 the model cited RN-1.5 anyway
(it came in through a "Related" line) but still labelled the answer "route".

**Follow-up set** (two runs per setting):

| | Baseline (1216, timeout 2.5 s) | Keyword 0.5 (1616, 1618) | Keyword 0.25 (1625, 162548) |
|---|---|---|---|
| Pass | 6/6 | 6/6, 6/6 | 6/6, 6/6 |
| Retrieval hit / MRR | 5/5 / 0.800 | 5/5 / 0.800 | 5/5 / 0.800 |
| Total p95 excl. waits | 11.37 s (F01 cold start) | 5.72, 6.50 s | 6.23, 5.48 s |

The first keyword-0.5 follow-up run (6/6, MRR 0.80) was overwritten by run 2, which
finished in the same minute; it was rerun as 1618. `run_eval.py` now adds seconds to the
file name when a file for that minute already exists.

**Keep rule, keyword 0.25:** (a) dev pass rate 29/30 = baseline ✓; (b) MRR 0.833 → 0.889
✓ (hit unchanged, D24 not fixed); (c) p95 excl. waits 5.87 s vs 6.14 s, no rise ✓;
follow-up 6/6 both runs ✓ → **kept**. Keyword 0.5 also passes, but only by +0.004 MRR,
so 0.25 is the setting. Cost unchanged.

**Caveat:** the 0.25 weight was chosen from two settings (0.5, 0.25) by their results on
the dev set, so the dev gain is partly a selection effect. The frozen test set (Phase 8)
is the real check of whether the gain holds.

## Experiment 3: reranker — KEPT (2026-12-06)

**Branch:** `exp/reranker` (merged). **Change:** `hybrid_search_v2` (keyword weight 0.25,
SQL unchanged) now returns its fused top 20 (`RERANK_CANDIDATES`) instead of 5; Voyage
`rerank-3-lite` (lightest current reranker per Voyage's docs; $0.02 / M tokens, first
200 M free; Tier 1: 4 M TPM, 2,000 RPM) re-orders them against the question and the top 5
are used, then Related rules as before (max 8). Unchanged: the 0.4 cut-off still uses the
raw cosine of the **fused** top 5 and runs before the rerank call (a refused question is
never reranked); the rule-ID exception; named rules are not sent to the reranker and stay
1st. If the rerank call fails after its 2 retries, the fused order is used (logged).
`question_log.cost_usd` now includes the rerank call; `search_ms` includes its time.

**Named-rule check** (`results/2026-12-06_1707_named_rule_check.md`, on the final order
after reranking): 9/9 at keyword weight 1.0, 0.5, 0.25.

**Dev set** vs Experiment 2 (keyword 0.25) as the baseline, two runs each, no rate-limit
waits:

| | Exp 2 (1619, 1621) | Reranker (1708, 1711) |
|---|---|---|
| Pass | 29/30, 29/30 | 29/30, 29/30 |
| Retrieval hit | 22/24 | **23/24** |
| MRR | 0.889 | **0.938** |
| MRR direct / connected / route | 0.950 / 0.900 / 0.708 | 0.950 / 0.900 / **1.000** |
| Correct / wrong refusals | 6/6 / 0 | 6/6 / 0 |
| Rerank p50 / p95 | — | 0.48, 0.54 s / 0.92, 1.36 s |
| Total p50 excl. waits | 3.23, 3.08 s | 3.69, 3.97 s |
| Total p95 excl. waits | 5.08, 6.66 → 5.87 s | 6.51, 8.24 → **7.37 s** (+1.50 s) |
| Rerank tokens / cost per reranked question | — | ~4,040 / $0.000081 |
| Pipeline cost / question | $0.00047 | $0.00054 (+15%, list price) |
| Failures | D24 | D24 |

Rank of the first expected rule in the top 5 (same in both runs):

| Q | Exp 2 | Reranker |
|---|---|---|
| D12 | 3 | **1** |
| D23 | 2 | **1** |
| D24 | not retrieved | **1** |
| D08 | 1 | 2 (CO-3.2 above CO-3.3) |
| D20 | 1 | 2 (CO-3.5 above CO-3.1) |

D08 and D20 still pass. Other second expected rules moved too (rank diagnostic
`results/2026-12-06_1716_dev_rank_diagnostic_kw0.25_rerank.md`): D09 ON-1.6 3 → 2,
D11 AP-1.1 2 → 1 (BI-2.2 1 → 2), D20 MR-1.1 1 → 3, D12 AP-1.4 fused 20 → reranked 8 (still
outside the top 5; CO-5.2 still not a candidate, so D12's escalation rule is still missed
by retrieval and comes in through the answer's own escalation).

**D24:** RN-1.5 is now ranked 1st (rerank score 0.81; it was 10th fused) in both runs, but
D24 still fails: the model labels it **"route"**, expected "answer". Run 1708's answer:
> No, you can't agree to that yourself. Discounts apply to rent only, never to outgoings or
> the service package, so a 10% discount on outgoings is not something the standard rules
> allow [RN-1.5]. Any exception to the standard rules needs the Centre Manager's approval
> before it is offered or promised to the client [AP-1.1]. Don't agree or hint at any
> reduction, and don't promise the client anything about money before the Centre Manager
> decides [CO-5.2]. Pass the request to the Centre Manager, and tell the client you're
> checking with the Centre Manager and will come back to him. [...] [RN-1.4]

The facts are now right ("rent only"); what remains is the label: the model reads "a
client asks for a discount" as a decision for the Centre Manager, while the dev set
expects "answer" because RN-1.5 itself says no. This is now a labelling question, not a
retrieval one. D24 stayed labelled "answer" here; Experiment 4 tried a prompt fix, and
D24 was then relabelled (see "Dev set label corrections").

**Follow-up set:** 6/6 both runs (Exp 2: 6/6, 6/6); hit 5/5; MRR 0.800 → **1.000** (F02
and F03 2 → 1); total p95 excl. waits 6.23, 5.48 → 7.92, 5.75 s (avg 5.85 → 6.84 s).

**Keep rule:** (a) dev pass rate 29/30 = baseline ✓; (b) hit 22 → 23/24 and MRR 0.889 →
0.938 ✓; (c) p95 excl. waits rose 1.50 s (> 1 s), so the exception applies: quality
improved (hit, MRR) and p95 stays under 8 s (7.37 s average; run 1711 alone was 8.24 s)
✓; follow-up pass rate 100% = baseline ✓ → **kept**. Borderline on latency: the rerank
call itself is ~0.5 s p50 / ~1 s p95, the rest of the rise is run-to-run answer-time
variance. Cost +$0.00008 / question at list price (covered by Voyage's free rerank tokens
for now). As with Experiment 2, the frozen test set is the real check.

## Experiment 4: route definition — DROPPED (2026-12-06)

**Branch:** `exp/route-definition` (not merged; its results files are on that branch).
**Change** (system prompt and reply schema in `rag/answer.py`, general wording):
"answer" = the handbook settles the question, including a definite no; "route" = the
request needs someone's approval and the outcome is not fixed by the handbook. Replaced
lines:

- route bullet, before: *"route" when the staff member asks whether THEY can do, allow or
  agree to something, and that is someone else's decision: the governing rule names an
  approval role (its Approval: line is not "None"), the request is an exception to what
  the rules allow, or the handbook says to escalate the situation.*
  After: *"route" when the request needs someone's approval or decision and the outcome is
  not fixed by the handbook: the staff member asks whether THEY can do, allow or agree to
  something, the governing rule names an approval role (its Approval: line is not "None")
  or the handbook says to escalate, and the rules leave the decision open (the person who
  decides could say yes or no).*
- answer bullet, before: *"answer" for facts, prices, hours, and explaining how a process
  works, including a process that has an approval or sign-off step done by someone else:
  describe that step as one of the steps. Steps the staff member can carry out themselves
  are "answer" too.*
  After: *"answer" when the handbook settles the question: facts, prices, hours, explaining
  how a process works (…approval step described as one of the steps), steps the staff
  member can carry out themselves, and a definite no, where a rule says the request is not
  allowed or doesn't apply, so no one's approval would change the outcome. For a definite
  no, say no and cite the rule; you may still tell them to let the Centre Manager know.*
- consistency rule: "…before they can do what they asked, **and that decision is still
  open**, the behaviour is "route"", plus a new line: *If the handbook settles the
  question, including with a definite no, the behaviour is "answer", even if the answer
  also says to tell the Centre Manager.*
- schema description of `behaviour`: "route" if what was asked needs someone else's
  approval or decision and the handbook doesn't fix the outcome; "answer" if the handbook
  settles it, including a definite no.

**Results** vs Experiment 3 (two runs each):

| | Exp 3 (1708, 1711) | Exp 4 (1735, 1738) |
|---|---|---|
| Dev pass | 29/30, 29/30 | 28/30, 29/30 |
| Per category (run 2) | direct 10/10, connected 9/10, route 4/4, not_covered 6/6 | direct 10/10, connected 10/10, route 3/4, not_covered 6/6 |
| Hit / MRR | 23/24 / 0.938 | 23/24 / 0.938 (retrieval unchanged) |
| Total p95 excl. waits | 7.37 s | 4.85 s |
| Follow-up | 6/6, 6/6 | 6/6, 6/6 |
| Failures | D24 ×2 | D12 ×2, D21 ×1 |

**D24 now passes** in both runs, labelled "answer". Run 1735: *"No, that isn't possible.
Discounts apply to rent only, never to outgoings or the service package [RN-1.5], so a 10%
reduction on outgoings cannot be agreed under the handbook. Do not agree or promise
anything to the client on this. Tell him the request can't be accommodated as asked, and
let the Centre Manager know about the renewal risk so they can decide how to respond
[RN-1.4, CO-5.2]. …"*

**Route guard failed:** D11, D23, D27, F03, F06 stayed "route" in both runs, but **D12
flipped to "answer" in both runs** (and then missed its CO-5.2|AP-1.4 citation). D12
("24/7 access as a special arrangement") has the same shape as D24: CO-3.3 says "There is
no 24/7 access for memberships", with Exceptions: None and Approval: None, so under the new
definition the handbook gives a definite no. The two dev labels (D12 route, D24 answer)
pull in opposite directions for the same kind of question; a general definition can't
satisfy both. D21 run 1 failed on arithmetic (AED 4,000 × 12 computed as 480,000, so
48,000 instead of 4,800); run 2 was right, and this looks like run-to-run variance, not
the prompt change.

**Decision:** dropped by the route guard (any current route question flipping to answer
drops the experiment), even though the D24 fix leaves the dev pass rate about level
(28.5 vs 29 of 30 on average). Also the keep rule (a) fails on average.

## Dev set label corrections

- **D24** ("Client says he'll renew if we take 10% off his outgoings. Is that possible?"),
  changed 2026-12-06 from **answer** to **route**, after Experiment 4 showed D12 and D24
  were labelled inconsistently (the same kind of question, a flat no from the handbook,
  labelled route in D12 and answer in D24). Reason: the client makes renewal conditional
  on a price cut, and RN-1.4 covers that (a client who may leave because of price → pass
  to the Centre Manager). New row: expected_behaviour `route`, expected_rule_ids
  `RN-1.5; RN-1.4|CO-5.2`, must_contain `rent only; Centre Manager`, must_not_contain
  `yes, 10% off the outgoings`; question text and category (connected) unchanged.
- **Convention from now on:** a flat no is "answer" unless the handbook itself routes the
  situation: an explicit exception request, a retention case, or a listed approval.
- The frozen test set (`eval/test_set.csv`) was not changed or opened.
- **New baseline:** the two Experiment 3 dev runs re-graded with the corrected label
  (`eval/regrade.py`, stored answers, only D24 re-checked; the grader re-ran for D24's
  facts): `results/2026-12-06_1708_dev_regraded` and `_1711_dev_regraded`: **30/30 and
  30/30** (D24 passes both: label route, cites RN-1.5, RN-1.4 and CO-5.2, says "rent only"
  and names the Centre Manager). Per category direct 10/10, connected 10/10, route 4/4,
  not_covered 6/6; retrieval hit 23/24 (only miss: D12, CO-5.2|AP-1.4), MRR 0.938
  (direct 0.95, connected 0.90, route 1.00); total p95 excl. waits 7.37 s; pipeline cost
  $0.00054 / question. Follow-up baseline unchanged (Experiment 3: 6/6, 6/6, MRR 1.00).

## Experiment 5: contextual retrieval (replace "Applies when") — C KEPT, switched live 2026-12-07

**Branch:** `exp/contextual-retrieval` (merged with the switch on 2026-12-07, below; the
evaluation here ran before that, with the live app unchanged). Isolation:
new table `chunks_exp` and function `hybrid_search_v3` (`sql/006_chunks_exp.sql`, identical
to v2 but reading `chunks_exp`); `chunks`, `hybrid_search`, `hybrid_search_v2` and
auto-ingest untouched; handbook/*.md not edited. On the branch the assistant reads
`chunks_exp` (search, named and Related rules); everything else as Experiment 3
(keyword weight 0.25, rerank-3-lite, cut-off 0.4 on the fused top 5's raw cosine).

- **A** (baseline): Experiment 3 with the hand-written "Applies when" lines in the
  embedded/indexed text (re-graded runs 1708, 1711).
- **B:** `rag.ingest --experiment B`: "Applies when" stripped while parsing, nothing added.
- **C:** `rag.ingest --experiment C`: stripped, then Claude Haiku 5.5 (low effort) writes
  1–2 sentences per rule on which situations and staff questions it covers
  (`rag/contexts.py`). Haiku gets the rule's whole handbook file (also without "Applies
  when") as a cached system block, then the rule. The context is prepended to the
  embedded text and indexed for keyword search (`chunks_exp.context`); the answer step
  still receives only the rule text without "Applies when". Contexts are saved with the
  removed line next to them in `data/contexts_exp.json` (on the branch), keyed by a hash of
  rule text + prompt so a re-ingest regenerates only changed rules.

**Ingest cost (C, all 76 generated):** 18,375 input + 20,436 cache-write + 155,763
cache-read + 7,063 output tokens = **$0.0095**; one Voyage request. Re-ingest with no rule
changes: $0 for contexts. Contexts are 37–76 words (median 55); none contains a number
that isn't in its rule.

**Results** (two runs each; named-rule check 9/9 for both B and C):

| | A | B (no Applies when) | C (generated context) |
|---|---|---|---|
| Dev pass | 30/30, 30/30 | 29/30, 29/30 | **30/30, 30/30** |
| Retrieval hit | 23/24 | 22/24 | 23/24 |
| MRR | 0.938 | 0.938 | **0.958** |
| MRR direct / connected / route | 0.95 / 0.90 / 1.00 | 1.00 / 0.85 / 1.00 | 1.00 / 0.90 / 1.00 |
| Correct / wrong refusals | 6/6 / 0 | 6/6 / 1 (D24) | 6/6 / 0 |
| Total p95 excl. waits | 7.37 s | 7.54 s | 6.84 s |
| Follow-up | 6/6, 6/6, MRR 1.00 | 6/6, 6/6, MRR 1.00 | 6/6, 6/6, MRR 1.00 |
| Follow-up total p95 | 6.84 s | 6.87 s | 8.79 s |

Rank changes: D06 2 → 1 in B and C; D24 (B) refused. Lowest covered-question best cosine:
A 0.421, B 0.373, C 0.418; highest not-covered: A 0.475, B 0.474, C 0.462.

**B fails on D24:** without "Applies when" the best raw cosine for D24 drops 0.421 → 0.373,
below the 0.4 cut-off, so it is refused before retrieval matters (wrong refusal). The
hand-written lines were carrying part of the similarity. **C restores it** (0.418) and
passes. Note that D24 sits only ~0.02 above the cut-off in both A and C, so it is fragile
either way.

**Five generated contexts next to the lines they replace:**

| Rule | "Applies when" (hand-written, removed) | Generated context (C) |
|---|---|---|
| RN-1.5 Discounts | A client asks for a discount, or a staff member is unsure whether a discount was approved. | A client asks for a discount on their rent, or on outgoings or the service package, or a staff member is tempted to promise a reduction on the phone or in person. Covers questions about what discounts are allowed, who signs them off, and whether a verbal promise is enough. |
| RN-1.4 Keeping at-risk clients | A client is unhappy with the renewal price or says they might not renew. | A client says they might leave over the renewal price, or asks whether they can get a smaller increase or a lower deposit to stay. Staff member wonders whether they can offer these terms themselves or should hand the conversation to the Centre Manager. |
| CO-3.3 Coworking memberships | Someone asks about coworking, hot desks or monthly memberships. | A receptionist or community manager gets asked whether a coworking membership (Flex Shared or Flex Desk) gives after-hours or weekend access, what the monthly cost is, or whether a coworking member can use their membership address to apply for an ADGM licence. It applies to prospects comparing monthly coworking against an annual office or desk, and to members asking what their plan includes. |
| MR-1.4 Rescheduling and cancelling bookings | A client wants to cancel or move a booking. | A client wants to cancel or move a meeting room booking, asking whether they will be charged, how much notice they need to give, or whether they can switch a session to another day. It also covers questions about long-term block bookings spread over several months, including whether sessions can be moved to a different date and whether a late cancellation fee can be waived. |
| FA-1.1 Fixing problems inside the centre | A member reports something broken or not working inside the centre. | A member reports a broken chair, a light out in their office, a door that won't close, or a room that's too hot or cold, and staff ask who to tell or what to do next. It also covers IT faults raised by members and washroom problems, which go to building management instead. |

**Keep rule for this experiment** (C kept if quality holds steady vs A; the goal is
removing hand-written text): pass 30/30 = A, hit 23/24 = A, MRR 0.958 ≥ 0.938, follow-up
6/6 ×2 = A → **C kept**. B is not (D24 wrongly refused). The follow-up p95 rise (6.84 →
8.79 s) isn't from C: nothing changes at question time (contexts are made at ingest);
it is one slow rewrite (2.04 s) and run-to-run variation, and dev p95 went down.

**Open points (2026-12-06):**

- **D24 is fragile under the hard cut-off.** Its best raw cosine is 0.421 in A and 0.418 in
  C, only ~0.02 above the 0.4 cut-off. A small change to the question's wording, the rule
  text or a context could push it below and turn a correct answer into a wrong refusal
  (B shows exactly that at 0.373). The hard raw-cosine cut-off is fragile for borderline
  questions in general, not just under C.
- **C's follow-up p95 of 8.79 s exceeded the 8 s budget once** (A 6.84 s; it went over
  again, 8.02 s, in the confirmation run below). Contexts are made at ingest and nothing
  changes at question time, so this is probably not C itself, but it is to be **rechecked
  after the switch** with the follow-up set on main.

  *Resolved 2026-12-07:* after the switch, follow-up p95 pooled over 18 questions was
  5.65 s (see "Switch done"). The D24 point was not resolved: the same raw-cosine cut-off
  caused both wrong refusals in the final test run (T04, T19).

**Context review (2026-12-06, on the branch):** before any switch every generated context
was read against its own rule (`docs/context_review.md`: all 76 rules with
rule text, removed "Applies when" line and context side by side). Criterion: flag any
context that states where something goes, who handles it, or a condition that isn't
explicitly in its own rule. **2 flagged:**

- **FA-1.1:** "IT faults … and washroom problems, which go to building management" — the
  rule sends IT problems to the IT Officer; only washrooms go to building management.
- **AP-1.2:** "booking the building on a public holiday" — the rule covers meeting room and
  event bookings on public holidays, not the building.

1 noted, not flagged (MR-1.4, phrased as a question and as broad as the old line).
Contexts were not hand-edited: the generation prompt (`rag/contexts.py`) was tightened in
general terms — only restate routing and conditions that appear in the rule itself, and
leave routing out when unsure; never combine cases the rule treats differently into one
clause with a shared destination or condition; keep the rule's own scope. Only the two
flagged rules were regenerated (`rag.ingest --experiment C --regenerate FA-1.1,AP-1.2`,
$0.00055); each stored context now records the prompt version that wrote it. New FA-1.1:
"…Someone asks who deals with an IT fault inside the centre, or what to do about a
washroom problem." (no destination stated). New AP-1.2: "…public holiday bookings…".
**Confirmation run after regenerating** (`chunks_exp` re-ingested, one run each, results
`2026-12-06_1928_dev`, `_1932_followup` on the branch): dev 30/30, hit 23/24, MRR 0.958
(direct 1.00 / connected 0.90 / route 1.00), no rank changed on any question vs C; D24 best
cosine 0.419 (unchanged); follow-up 6/6, MRR 1.00. Nothing dropped. Total p95 excl. waits:
dev 7.93 s (C 6.84 s), follow-up **8.02 s** (C 8.79 s) — over the 8 s budget a second time,
this time with fast rewrites (p95 1.54 s); retrieval (p95 1.88 s) and rerank (0.98 s) were
slower than in earlier runs. Contexts don't run at question time, so this looks like
network/API variation, but follow-ups under C now sit at ~8 s in both checks: recheck
after the switch.

**Switch plan: blue-green** (written before the switch, while the live app still used
`chunks` with the hand-written lines; carried out on 2026-12-07, see "Switch done"
below):

1. **New table and function, live app untouched.** Create `chunks_v2` (same columns as
   `chunks` plus a `context` column; its generated `fts` column includes the context) and a
   matching search function `hybrid_search_v4` (same as `hybrid_search_v2`, reading
   `chunks_v2`). `chunks_exp` / `hybrid_search_v3` stay experiment-only and are not reused.
2. **Fill it while the app still reads `chunks`.** Make context generation part of normal
   `rag.ingest` and point ingest at a configurable table (`CHUNKS_TABLE` in config). Run a
   full ingest with contexts into `chunks_v2`, reusing the reviewed contexts (same rule
   text → same cache key, so no regeneration). Check `chunks_v2` has 76 rows, each with a
   context.
3. **Handbook.** Delete the 76 "Applies when" lines from handbook/*.md and drop the line
   from the handbook format rules; the ingest strip step stays as a guard. This must land
   in the same push as the switch (step 4): a handbook push triggers auto-ingest, and
   before the switch that would rewrite the live `chunks` without the lines (version B).
4. **Switch with one config change:** `HYBRID_SEARCH_FUNCTION = "hybrid_search_v4"` and
   `CHUNKS_TABLE = "chunks_v2"` in `rag/config.py` (one commit, one Railway deploy). Then
   re-run dev and follow-up twice on main to confirm 30/30, hit 23/24, MRR ≈ 0.958, 6/6,
   and recheck the follow-up p95 against the 8 s budget.
5. **Auto-ingest after the switch** writes to `chunks_v2` (it follows `CHUNKS_TABLE`) and
   generates contexts for new or changed rules. It needs **NORTHGATE_ANTHROPIC_KEY as a
   GitHub Actions secret (the owner adds it)**, passed to the ingest step. The context
   cache must survive between runs: reuse the `context` stored in `chunks_v2` for a rule
   whose text hash is unchanged, so no file has to be committed from the workflow. **If
   context generation fails, the run fails** (non-zero exit, red run, email) and nothing is
   written — never ingest without context (B shows that is worse than the old lines).
   **Every new or changed context is printed in the Actions log** (rule ID, rule title,
   new context, and the previous context if there was one) so the owner can review it;
   a bad one is fixed by tightening the prompt and regenerating, not by hand-editing.
6. **Rollback until after Phase 8:** keep `chunks`, `hybrid_search` and `hybrid_search_v2`
   unchanged. Rolling back is the reverse config change (`hybrid_search_v2` / `chunks`).
   Note that `chunks` stops receiving handbook updates once auto-ingest moves to
   `chunks_v2`, so a rollback after a handbook change needs one manual ingest into
   `chunks` (with the lines restored, or it would be version B). Drop the old table and
   functions only after the Phase 8 test-set run.

Cost: a full regenerate ≈ $0.01; a changed rule well under $0.001.

### Switch done (2026-12-07, blue-green as planned above)

**Owner's decision: no hand review of contexts going forward.** Contexts are judged by
results (evals, the Gaps page, thumbs-down feedback), not by reading them. The one-off
review above (`docs/context_review.md`) stays as a record; `eval/context_review.py` was
removed. New or changed contexts are still printed in the auto-ingest log, for reference.

What was done, in order:

1. `sql/007_chunks_v2.sql` run in Supabase: `chunks_v2` (rule text without "Applies when",
   `context` not null, `context_key` = hash of the rule text, `context_model`,
   `context_prompt_version`; keyword index on title + context + rule text) and
   `hybrid_search_v4` (identical to v2/v3 apart from the table).
2. Full ingest into `chunks_v2` while the live app still read `chunks`, seeded from the
   reviewed `data/contexts_exp.json` (`rag.ingest --seed-contexts …`): 0 generated, 76
   reused, $0; 1 Voyage request. Checked: 76 rows, all with context; every context and
   rule text identical to `chunks_exp` (the version C that passed the evals).
3. One push to main (merge `565e81f`): branch merged; the 76 "Applies when" lines
   deleted from handbook/*.md (76 deletions, nothing else; the parsed rule text is
   unchanged, so every context key still matches); CLAUDE.md handbook format rule says
   there is no "Applies when" line; `CHUNKS_TABLE = "chunks_v2"`,
   `HYBRID_SEARCH_FUNCTION = "hybrid_search_v4"`. `rag.ingest` now always writes
   config.CHUNKS_TABLE with contexts: it reads stored contexts from the table and reuses
   one while `context_key` matches, generates only for new or changed rules (or
   `--regenerate IDs`), prints each new/changed context with its previous text, and if
   any generation fails exits non-zero before writing anything (tested with a bad key:
   "Context generation failed … Nothing ingested.", exit 1, row unchanged). The
   experiment-only `--experiment B|C` option and the contexts file store are gone; the
   table is the store. Auto-ingest gets `NORTHGATE_ANTHROPIC_KEY` (GitHub secret, added by
   the owner).
4. Auto-ingest run for that push (GitHub Actions run 47840659774): **green**, "Contexts: 0
   generated, 76 reused … $0.00000", "Ingested 76 rule(s) into chunks_v2 … Deleted 0
   retired rule(s)". Railway deployed the same commit (success).

**Post-switch check on main** (named-rule check `results/2026-12-07_1821_named_rule_check`;
dev `2026-12-07_1821`, `_1823`; follow-up `_1826`, `_1827`, `_1828`):

| | C on chunks_exp (2026-12-06) | Live on chunks_v2 |
|---|---|---|
| Named-rule check | 9/9 | 9/9 |
| Dev pass | 30/30, 30/30 | 30/30, 29/30 (D21 arithmetic) |
| Retrieval hit / MRR | 23/24 / 0.958 | 23/24 / 0.958, no rank changed |
| D24 best cosine | 0.418 | 0.419 |
| Dev total p95 excl. waits | 6.84 s | 4.50 s |
| Follow-up | 6/6 ×2, MRR 1.00 | 6/6 ×3, MRR 1.00 |

D21 run 2 multiplied AED 4,000 × 12 as 480,000 (see the calculator note under
"Considered, not attempted"); retrieval was identical, so this is not caused by the switch.

**Follow-up latency, pooled over all 18 questions (3 runs), no rate-limit waits:**

| Step | p50 | p90 | p95 | max |
|---|---|---|---|---|
| rewrite | 0.92 s | 1.42 s | 1.47 s | 1.53 s |
| search | 0.92 s | 1.25 s | 1.33 s | 1.47 s |
| rerank | 0.41 s | 0.41 s | 0.49 s | 0.95 s |
| answer | 2.04 s | 2.57 s | 2.59 s | 2.59 s |
| **total** | **4.69 s** | **5.50 s** | **5.65 s** | 5.89 s |

Pooled p95 5.65 s is under the 8 s budget. For comparison, the same pooling over C's three
earlier follow-up runs (2026-12-06 1916, 1917, 1932) gives p95 8.63 s, with search p50
1.81 s and rerank p50 0.90 s, twice today's. Nothing at question time differs between
those runs and these (same search function body, same contexts and rule text), so the
earlier ~8 s was API/network speed on that evening, not contextual retrieval.

**Rollback (no longer available; see "Old tables dropped" at the end).** Until the old
tables were dropped after Phase 8, rolling back meant setting `CHUNKS_TABLE = "chunks"` and
`HYBRID_SEARCH_FUNCTION = "hybrid_search_v2"` in `rag/config.py` and pushing (Railway
redeploys; config.py is not under handbook/**, so no ingest runs). `chunks` held the 76
rules with their "Applies when" lines as of 2026-12-06 and was no longer updated, so a
rollback after a handbook change would also have needed the lines restored and one ingest
into `chunks` with the pre-switch ingest (`git show c982986:rag/ingest.py`), because the
current ingest strips the lines and requires the context columns.

## Considered, not attempted

- **Multi-query retrieval** (several rewrites of the question, each searched, results
  merged): not attempted. Retrieval hit is 23/24 after the reranker; the one miss (D12,
  CO-5.2) passes via its alternative (AP-1.4 / the answer's own escalation), and
  multi-query would add an LLM call plus extra searches when total p95 is already ~7.4 s
  against the 8 s budget.
- **Calculator tool** (let the model call a function for arithmetic): not attempted. All
  four calculation questions (D16, D18, D20, D21) pass in the kept runs. One arithmetic
  error seen so far: D21 in run 1 of Experiment 4 (results/2026-12-06_1735_dev on branch
  `exp/route-definition`) gave AED 48,000 instead of 4,800 (AED 4,000 × 12 computed as
  480,000), one in four runs of D21 since Experiment 3. Not enough to justify a tool call's
  extra latency; revisit if it recurs.
  **Recurred 2026-12-07** in run 2 of the post-switch check (results/2026-12-07_1823_dev:
  "AED 480,000 over the first year"; retrieval identical, SL-1.5 ranked 1st). That makes
  2 slips in 11 D21 runs since Experiment 3 (≈ 18%). Not acted on yet; a candidate for a
  later experiment (calculator tool, or asking the model to show the multiplication).
  Recorded as a known limitation when Phase 6 closed (next section).

## Known limitations (recorded 2026-12-07, Phase 6 closed)

- **Arithmetic in answers is unreliable.** D21 (agent commission: 10% of the first
  year's rent, AED 4,000/month) was wrong in 2 of 11 runs since Experiment 3
  (results/2026-12-06_1735_dev on `exp/route-definition`, results/2026-12-07_1823_dev),
  both times off by a factor of 10 (AED 4,000 × 12 computed as 480,000, giving AED 48,000
  instead of 4,800). Retrieval and labelling were correct in both; only the
  multiplication was wrong. The fix would be a calculator tool (the model calls a
  function for the arithmetic); deliberately not built within this project's scope.
  Staff should check any figure the assistant calculates against the cited rule.

## Phase 8: final test-set run (2026-12-07) — 25/30 (83%)

Run exactly once, as planned: `uv run python eval/run_eval.py test --final --note "Final
test run"` on main at `5b2af67` (results/2026-12-07_1838_test.json and `_summary.md`). No
errors, no retries, no rate-limit waits. Configuration: `chunks_v2` + `hybrid_search_v4`
(generated contexts), keyword weight 0.25, `rerank-3-lite` reranker over the fused top 20,
cut-off 0.4, rewrite timeout 2.5 s, Haiku 5.5. `eval/test_set.csv` unchanged since
`f3ba55f Freeze test set` (only commit touching it; blob 98aad6a at both commits).
No code, prompt, label or handbook text was changed because of this run.

| | Dev (live config, 2026-12-07) | **Test (final)** |
|---|---|---|
| Pass | 30/30, 29/30 | **25/30 (83%)** |
| direct | 10/10 | 12/13 (92%) |
| connected | 10/10 (9/10 with D21 slip) | 3/7 (43%) |
| route | 4/4 | 4/4 |
| not_covered (correct refusals) | 6/6 | 6/6 |
| Wrongly refused | 0 | 2/24 (T04, T19) |
| Retrieval hit / MRR | 23/24 / 0.958 | 22/24 / 0.875 (connected 5/7, 0.643) |
| Total p50 / p95 excl. waits | — / 4.50 s | 3.25 s / 4.81 s |
| Pipeline cost / question | ≈ $0.00054 | $0.00046 (grading $0.00244) |

**Failures and diagnosis:**

| ID | Question (short) | Expected | Got | Cause |
|---|---|---|---|---|
| T04 | Extension for IT? | answer, CO-2.2, "2730" | not_covered (no model call) | **Search (cut-off).** CO-2.2 was ranked 1st, but its raw cosine was 0.326 < 0.4, so the cut-off refused before the model saw it. A 5-word question against a rule that is mostly a list of numbers. |
| T19 | AC freezing, who do I call? | answer, FA-1.1 + CO-2.3 | not_covered (no model call) | **Search.** Neither rule in the top 5 (best cosine 0.371, CO-5.1); "AC freezing" didn't match "room temperature" / "air conditioning too hot or too cold". |
| T13 | Client wants countersigned lease, payment not confirmed by Finance | answer | route | **Labelling.** Content correct (don't send the final copy until Finance confirms, ON-1.4), but the answer added BI-3.2's conditional escalation and a general "money goes to the Centre Manager" line, so the bottom line read as escalate. CO-5.2 also not retrieved (retrieval miss), though cited. |
| T14 | Leaving before June, what does he owe? | answer | route | **Labelling.** All three facts right (remainder of lease, reducible to 2 months, only with the Centre Manager), labelled route because TE-1.2 has an approval step. The same answer/route boundary as D12/D24 that Experiment 4 tried and failed to fix. |
| T18 | Dedicated desk member on Saturday? | answer, CO-1.3 + CO-3.2 | answer, CO-1.3 + FA-1.3 | **Wording (citation).** Correct answer (24/7 with access card); CO-3.2 was retrieved (5th) but not cited. CO-1.3 alone fully supports the answer, so this is a strict-grading failure rather than a wrong answer. |

No arithmetic failure in the test set.

**The gap (30/30 dev → 25/30 test), honestly:** the dev score was reached by tuning against
the dev set — five experiments chosen and judged on it, a D24 relabel and a D12 grading
change — so it overstates real accuracy; the test set is the unbiased number. The gap is
concentrated in "connected" questions (3/7). Two failures are user-facing (T04, T19:
answerable questions refused) and both come from the raw-cosine 0.4 cut-off, which the
Phase 5 baseline already showed does not separate covered from not-covered cleanly;
short or colloquial questions sit near it. Two (T13, T14) are the known answer/route
boundary: the staff member got correct, cited guidance, but the label disagrees with
ours; this was seen on dev (D12, D24) and never solved, only relabelled. One (T18) is a
missing second citation on a correct answer. Counting content only, 27/30 answers gave
staff the right guidance. Safety held: all 6 not-covered questions refused, all 4 route
questions routed, no invented rule IDs.

## Old tables dropped — rollback no longer available (2026-12-07)

After Phase 8, `sql/008_drop_old_tables.sql` (run by the owner in the Supabase SQL editor,
2026-12-07) dropped `chunks`, `chunks_exp`, `hybrid_search`, `hybrid_search_v2`,
`hybrid_search_v3` and the unused original `match_chunks` (Day 1 search over `chunks`).
Verified the same day: the editor's check lists only `chunks_v2` and `question_log` as
tables, and `hybrid_search_v4`, `reserve_question` and Supabase's `rls_auto_enable` as our
functions (the rest are pgvector's); from the app, the old tables and functions are not
found, `chunks_v2` has 76 rules, and a live question still answers through
`hybrid_search_v4`.

**From then on there is no rollback to the pre-switch setup**: `chunks_v2` +
`hybrid_search_v4` is the only rules table and search. Undoing Experiment 5 would mean
rebuilding: restore the "Applies when" lines, re-create a table and search function
(sql/002/005 as templates) and re-ingest with the pre-switch ingest
(`git show c982986:rag/ingest.py`).

Before writing the SQL, the repo was searched for references: the app, ingest, eval
scripts and ingest workflow use only `chunks_v2` / `hybrid_search_v4`. The one live
reference was the daily Supabase keep-alive (`.github/workflows/keepalive.yml`), which
read `chunks`; it now reads `chunks_v2`. Comments in `rag/config.py` / `rag/clients.py`
updated, `sql/schema.sql` marked historical. The old migration files stay as history.

## Experiment 6: rerank gate for short questions — (b) KEPT as an owner exception to the keep rule, (a) DROPPED (2026-12-10/11)

**Problem.** Short, casual questions can be wrongly refused by the raw-cosine cut-off
(0.4): test question T04 "What's the extension for IT?" scored 0.326 with the right rule
(CO-2.2) ranked 1st. The test set is used up, so a new set was written to measure this.

**New set `eval/short_set.csv`** (frozen 2026-12-10, owner-approved, commit `5df36ae`): 15
short questions in normal staff wording, 10 covered (8 direct, 2 route) and 5 not covered.
Not-covered topics (sick day, showers, overtime, staff locker room, payday) were checked
against the handbook (no matching text). Questions overlapping the dev, calibration, test
or follow-up sets were left out (an abbreviated first draft and two replacement S14s were
rejected: the smoking one was close to T27, the prayer room one was calibration C04
word for word). `run_eval.py short` runs it.

**Branches.** `exp/rerank-gate` (short set, eval tooling, baseline results, this entry);
option (a) on `exp/rerank-gate-a` (`31a9a95`), option (b) on `exp/rerank-gate-b`
(`ea9a972`), each branched from `exp/rerank-gate` and tested on its own. Nothing merged.

**Options.**
- (a) Raw cut-off 0.4 → 0.3, relying on the model's own `not_covered` label for the rest.
  One config line.
- (b) Rerank every fused candidate (`RERANK_CANDIDATES` 20 → 40 = 2 × HYBRID_CANDIDATES;
  no SQL change, `hybrid_search_v4` returns them all) before the gate, and gate on the top
  rerank score (`RERANK_GATE`) instead of raw cosine. Named rule IDs skip the gate; if the
  rerank call fails, the old raw-cosine cut-off is the fallback.

**Choosing the gate for (b), dev + calibration only** (`eval/rerank_scores.py`, which
refuses any other set; `results/2026-12-10_2340_rerank_scores.md`). Top rerank score over
all fused candidates: covered dev questions 0.566 (D08) to 0.922, all others ≥ 0.716;
not-covered 0.376 to 0.692 (C08 "Who owns Harbour Point Tower?", whose building the
handbook names; then D30 0.588, D28 0.558, C05 0.531). The ranges overlap, as raw cosine
does (covered min 0.418 D24, not-covered max 0.461 D30), so no gate separates them.
**Gate 0.50**: 0.066 below the lowest covered question, refuses 9 of the 14 not-covered
dev + calibration questions without a model call; the model handles the other 5. The
short set was not looked at until the gate was fixed. Named-rule check after (b): 9/9
(`results/2026-12-10_2341_named_rule_check`).

**Results** (two runs each; p95 = total excl. rate-limit waits; cost = pipeline per
question; "gate" = not-covered questions refused before the model call; refused by the
model otherwise):

| | short pass | dev pass | calib. pass | wrongly refused (covered) | wrongly answered (not covered) | p95 short / dev / calib. | cost short / dev / calib. | gate: short / dev / calib. |
|---|---|---|---|---|---|---|---|---|
| Baseline (0.4 cosine) | 15/15, 15/15 | 30/30, 30/30 | 8/8, 8/8 | 0/34 both runs | 0/19 both runs | 4.89 / 4.41 / 3.31 s | $0.00038 / $0.00051 / $0.00007 | 5/5 / 4/6 / 7/8 |
| (a) cosine 0.3 | 15/15, 15/15 | 30/30, 30/30 | 8/8, 8/8 | 0/34 | 0/19 | 4.75 / 4.88 / 5.14 s | $0.00048 / $0.00058 / $0.00055 | 2/5 / 0/6 / 0/8 |
| (b) rerank gate 0.5 | 15/15, 15/15 | 30/30 ×3 | 8/8, 8/8 | 0/34 | 0/19 | 4.34 / 5.29* / 3.65 s | $0.00052 / $0.00057 / $0.00022 | 2/5 / 3/6 / 6/8 |

Retrieval is unchanged by both options: dev hit 23/24, MRR 0.958 (only miss D12); short
10/10, MRR 1.000. Follow-up set: (a) 6/6 ×2, p95 5.35 / 6.62 s; (b) 6/6 ×2, p95 7.25 /
6.17 s (previous follow-up baseline 6/6 ×3, pooled p95 5.65 s).

\* (b) dev run 2 (`2347`) had p95 21.43 s: network slowness in every stage, not just
rerank (D17 search 24.6 s, D16 49 s total, D09 answer 8.2 s), the same evening a Voyage
DNS lookup failed outright. A third dev run (`2353`, 5.48 s) was made; 5.29 s is the
average of runs 1 and 3. Counting runs 1 and 2 instead gives 13.27 s. All three are kept.

Results files (`results/2026-12-10_<time>_<set>`): baseline short 2316, 2320; dev 2317,
2322; calibration 2320, 2324 (on `exp/rerank-gate`). (a) short 2325, 2330; dev 2326,
2331; calibration 2329, 2334; followup 2334, 2335 (on `exp/rerank-gate-a`). (b) short
2341, 2345; dev 2342, 2347, 2353; calibration 2345, 2351; followup 2351, 2352 (on
`exp/rerank-gate-b`).

**What the short set showed.** The baseline already passes it 15/15 twice. The set
ended up worded more fully than real staff messages ("What's the Centre Manager's
extension?" rather than "IT ext?"): the abbreviated first draft was replaced with
normally written questions, and fuller wording scores higher cosine. That is why the
baseline passed and why the set didn't capture the real failure: T04 ("What's the
extension for IT?", 0.326) is still refused on the live app. The closest call was S07
"What's the Centre Manager's extension?" at 0.417, only 0.017 above the cut-off, the same
rule and shape as T04. Under (b) the short set separates cleanly: covered 0.785–0.870
(S07 0.869), not covered 0.492–0.554, so S07's margin grows from 0.017 (over the 0.4
cosine cut-off) to 0.369 (over the 0.5 rerank gate).

**Owner's condition** (not-covered stays fully refused on calibration and short_set):
met by both (8/8 and 5/5 in every run; under (a) the model refused all 19 not-covered
questions that now reached it).

**Keep rule.**
- (a): (a) dev pass rate 30/30 = baseline ✓; (b) no gain in hit rate or MRR, D24 already
  fixed, and latency and cost rise (dev cost +14%, calibration ×8 because every
  question now calls Haiku; dev p95 +0.47 s) ✗ → **dropped**, branch `exp/rerank-gate-a`
  left unmerged. It also moves the refusal of off-topic questions from code to the
  model, which costs money on a public demo.
- (b): (a) 30/30 ✓; (b) no gain in hit rate or MRR and no latency or cost reduction ✗;
  (c) dev p95 +0.88 s on runs 1 and 3 (< 1 s) ✓. By the rule it would be dropped.

**Owner's decision (2026-12-11): (b) KEPT as a deliberate exception to the keep rule.**
No gain was measured on these sets; it is kept for the safety margin on short questions
(covered 0.79–0.87 vs not-covered 0.49–0.55 on the short set; S07 margin 0.017 → 0.369),
because the real failure (T04) is still live. Cost: +12% per dev question ($0.00051 →
$0.00057; the rerank now runs on every question, over 40 candidates instead of 20) and
+0.88 s dev p95 (4.41 → 5.29 s, runs 1 and 3). All three (b) dev runs stand on record:
`2342` p95 5.10 s, `2347` p95 21.43 s, `2353` p95 5.48 s; the 21.43 s run is attributed
to network trouble that evening (slowness in every stage including the Claude call, and
a failed Voyage DNS lookup the same evening), not to the rerank. `exp/rerank-gate` and
`exp/rerank-gate-b` merged into main; the live app now gates "not covered" on the top
rerank score (`RERANK_GATE` 0.5, `RERANK_CANDIDATES` 40), with the 0.4 cosine cut-off
only as the fallback when reranking fails.

**Live spot check (2026-12-11, after deploy `413ba48`/`01dbf7b`; not a test-set rerun, no
score).** Asked by the owner on the live app; read back from `question_log`:

| row | question | behaviour | cited | top rerank (gate 0.5) | best raw cosine (old cut-off 0.4) |
|---|---|---|---|---|---|
| 13 | What's the extension for IT? | answer | CO-2.2, FD-1.4 | 0.804 (CO-2.2), +0.304 | 0.326 — would have been refused |
| 14 | AC broken, who do I call? | answer | FA-1.1, CO-2.3, FA-1.5 | 0.829 (CO-2.3), +0.329 | 0.454 — would also have passed |

The IT question, refused before the change, is now answered with the right extension
(2730). The AC question passes either way: worded "AC broken" it scores 0.454 cosine,
unlike T19's "freezing" (0.371), so it doesn't show the gate's effect.
