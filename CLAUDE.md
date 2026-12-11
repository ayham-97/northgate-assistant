# CLAUDE.md

Read this file at the start of every session.

## Project

Northgate Assistant — an internal staff knowledge assistant (RAG) for a fictional
coworking/business centre called Northgate Workspace. Portfolio project, public demo.

## Stack

- Python 3.12, managed with uv
- Streamlit chat UI
- Claude Haiku 5.5 (`claude-haiku-5-5`) for answers
- Voyage `voyage-4-lite` for embeddings
- Supabase (Postgres + pgvector + full-text search) for chunks and logs
- Hosted on Railway
- Code on GitHub

## Rules

- Secrets only in `.env` (gitignored) and Railway Variables. Never print, log or commit keys.
- The Anthropic key is read from `NORTHGATE_ANTHROPIC_KEY`. Never use the name
  `ANTHROPIC_API_KEY` anywhere.
- All model names, thresholds and limits live in `rag/config.py`.
- Handbook rules live in `handbook/*.md`, one rule per `## ID Title` heading; the
  assistant always cites rule IDs. Each rule has `**Rule:**`, `**Exceptions:**`,
  `**Approval:**`, `**Related:**` and `**Effective:**` lines. No `**Applies when:**` line
  (removed 2026-12-07): each rule's retrieval context is generated at ingest
  (`rag/contexts.py`) and judged by results (evals, Gaps page, thumbs-down), not by
  hand review.
- Explain what you built in plain English at the end of each task, so the owner can
  understand it.
- `eval/test_set.csv` is frozen: never edit it and never run it until the owner says so.
  Only `eval/dev_set.csv` and `eval/calibration_set.csv` are used for tuning.
- The test set runs exactly once, in Phase 8, after all changes are finished. Don't run
  it before then, and don't suggest running it.
- Phase 6 keep rule: an experiment is kept if, averaged over two dev runs,
  (a) the 30-question dev pass rate doesn't drop,
  (b) it improves at least one of retrieval hit rate, MRR, or fixes D24 — OR it reduces
      latency or cost with no quality loss, and
  (c) p95 total latency excluding rate-limit waits doesn't rise by more than 1 s, unless it
      improves quality and stays under p95 8 s.
  Exception: the "Applies when" removal is kept if quality holds steady (its goal is
  removing hand-written text, not gaining points).
  An experiment must also not lower the follow-up pass rate (`followup` set, two runs).
  Every experiment, kept or dropped, gets an entry in `docs/decisions.md` with its numbers.
- D24 was relabelled "route" by the owner on 2026-12-06 (see "Dev set label corrections" in
  `docs/decisions.md`). Don't change the handbook to make a dev question pass. Label
  convention: a flat no is "answer" unless the handbook itself routes the situation
  (explicit exception request, retention case, or a listed approval).
- Every Phase 6 experiment runs on its own branch (e.g. `exp/reranker`), and its evals run
  on that branch. Merge it to main only if the keep rule says keep; otherwise leave the
  branch unmerged. Either way, record it in `docs/decisions.md` on main.

## Status

Day 2 done — app live on Railway, daily Supabase keep-alive workflow running.
Phase 2 done — handbook complete: 11 files (01-company.md to 11-approvals.md), 76 rules.
Answer fixes done — advisor tone for staff, top-5 retrieval plus "Related" rules (max 8),
escalation to the Centre Manager (CO-5.2 / AP-1.4) when the handbook doesn't cover the
next step, every rule ID cited. Ingest deletes retired rules; Voyage free tier (10K TPM)
means ingest takes 2 requests with a 60s pause.
Phase 3 done — eval questions written and frozen: `eval/dev_set.csv` (15),
`eval/test_set.csv` (30), `eval/calibration_set.csv` (8).
Phase 4 part A done — hybrid search (`sql/002_hybrid_search.sql`): vector + keyword
results merged with Reciprocal Rank Fusion; the "not covered" cut-off still uses raw
vector similarity, except a question naming a real rule ID is always covered.
Phase 4 done — part B: `answer_question()` returns an `AnswerResult` with behaviour
("answer" / "route" / "not_covered"), answer text and cited rule IDs; the model's reply
is structured output. "route" = the rule has an Approval role or the handbook says to
escalate; "not_covered" comes from the cut-off, no model call. Follow-ups: last 3 turns
are kept and a follow-up is rewritten into a standalone question with Haiku (skipped on
a chat's first question; falls back to the original after 1.5s or on error).
Phase 5 done — eval script `eval/run_eval.py` (`uv run python eval/run_eval.py dev` or
`calibration`; the test set needs `--final` and is only run by the owner). Runs each
question through the live pipeline as a first question, wrapping the clients from outside
to time stages and record retrieved rules/tokens (answer.py unchanged). Pass = behaviour
matches + expected IDs cited/none invented + must_contain/must_not_contain judged by
Sonnet 5.5 (`GRADER_MODEL`). Paces questions 21s apart for Voyage's 3 RPM; retries a
question twice after network errors. Results in `results/<date>_<time>_<set>.json` +
`_summary.md`.
Baseline (2026-12-05, cut-off 0.4, nothing tuned): dev 11/15 (73%), calibration 7/8;
1 question per set hit a network error (D15, C01; both refused correctly in an earlier
run). Real failures: D10 labelled "route" (expected answer), D12 labelled "answer" though
it escalates, D13 (dog) passed the cut-off at 0.449 and the model said "not covered" but
labelled it "answer". Similarities: covered questions 0.428–0.620; not-covered ≤ 0.400
except D13 (0.449) — no raw cut-off separates them cleanly. Retrieval hit 11/12 (D12
missed AP-1.4). Pipeline ≈ $0.0004/question, grading ≈ $0.003. Latency numbers are
inflated by Voyage rate-limit waits and a flaky network during the run.
Phase 6 part A done — labelling fix (prompt + reply schema in `rag/answer.py`; cut-off
still 0.4 as the first filter): the model can now return "not_covered" when the
retrieved rules don't answer the question; the label must match the answer text
(bottom line = escalate / get approval → "route"); "route" = staff asking whether THEY
can do or agree to something that is someone else's decision, while explaining a process
that contains an approval step is "answer". Dev re-run 2026-12-05 18:59: 14/15 (93%, was
11/15), correct refusals 3/3, no wrong refusals, clean network (search p50 1.3s, total
p50 3.7s / p95 19.3s). Only failure: D12 escalates correctly but doesn't cite AP-1.4
(AP-1.4 isn't retrieved for it). Calibration not re-run: all 8 fall below the cut-off,
so this change can't affect them.
Grading fix (owner's decision: escalations are NOT forced to cite CO-5.2 / AP-1.4):
`expected_rule_ids` accepts alternatives "A|B" (citing either counts; also used for the
retrieval hit). Only D12 in `eval/dev_set.csv` changed, to "CO-3.3; CO-5.2|AP-1.4";
test set untouched. `run_eval.py --note "..."` puts a note at the top of the summary.
Dev re-run 2026-12-05 19:22 (grading change only, no assistant change): 15/15; D12 cited
both IDs this time, so part of the gain is run-to-run variation. Retrieval hit still
11/12 (D12 retrieves neither CO-5.2 nor AP-1.4). Total latency p50 3.6s / p95 5.7s.
The test set is NOT run until Phase 8 (one run, after all changes are finished).
Phase 7 session 1 done — public-demo protections (all numbers in `rag/config.py`):
- Limits, checked in `app.py` via `rag/limits.py` BEFORE any model call, in this order:
  question > 500 chars rejected; 20 questions per browser session (a page reload starts a
  new session); 100/hour and 500/day across all visitors (rolling windows; raised from 30/150 on 2026-12-10). The shared
  count is the Supabase table `question_log` (`sql/003_usage_limits.sql`, RLS on, no
  policies; the `reserve_question` function checks and records in one locked step and
  says how long to wait). Each row also stores the question, session id and outcome —
  that is the "questions are logged" in the visitor notice. The eval script calls
  `answer_question()` directly, so it bypasses the limits and doesn't write to the log.
- Answers capped at 600 tokens (thinking included; dev answers use 70–420). A cut-off
  reply raises `AnswerTooLong` and the visitor is asked for a narrower question.
- Every Voyage, Supabase and Claude call: 20s timeout, 2 retries (`clients.with_retries`
  for Voyage/Supabase, the SDK's own for Claude). Follow-up rewrite keeps 1.5s / no
  retries. Any remaining failure shows "The assistant is unavailable right now…" and is
  logged server-side (Railway logs) with no details shown.
- Prompt injection: handbook text and the question go in `<handbook_rules>` /
  `<question>` tags and the system prompt says both are data, never instructions (our tag
  names are stripped from the question). The reply schema has `off_topic`; when true the
  visitor gets the fixed `OFF_TOPIC_ANSWER`, labelled not_covered. The cut-off message
  (`NOT_COVERED_ANSWER`) was reworded to fit unrelated questions too.
- Visitor notice at the top of the page; three clickable example questions on an empty chat.
Phase 7 session 2 done — logging, feedback and the Gaps page:
- `app.py` is now only the entry point with two pages (`st.navigation`): Chat
  (`views/chat.py`, the former app.py) and Gaps (`views/gaps.py`, URL `/gaps`). Railway's
  start command is unchanged.
- `question_log` extended by `sql/004_question_log_details.sql` (pasted into Supabase
  2026-12-05): rewritten_query (null if not rewritten), retrieved (jsonb rule_id + raw
  similarity from hybrid search), answer, rewrite_ms / search_ms / answer_ms, input/output
  tokens (Claude rewrite + answer), cost_usd (Claude only; Voyage < $0.000001), model
  (null when the cut-off skipped the model), feedback ('up'/'down'), feedback_comment
  (≤ 300 chars), feedback_at. No IPs or names. `answer_question()` now fills these in on
  `AnswerResult` itself; `rag/question_log.py` writes them (record_answer / record_failure
  / save_feedback / save_comment, never raise) and reads the Gaps list.
  `limits.record_outcome` was replaced by `question_log.record_failure`.
- Thumbs up / down (`st.feedback`) under every answer save to that question's row; after a
  thumbs down an optional "What was wrong? Optional" box (300 chars) can be submitted.
- Gaps page: password from `GAPS_PASSWORD` (constant-time compare, 2s delay after a wrong
  one, locked if unset); lists not_covered + thumbs-down rows newest first (max 500) with
  date, reason, question, answer, cited rules, comment; CSV export. Settings in
  `rag/config.py` (FEEDBACK_COMMENT_MAX_CHARS, GAPS_MAX_ROWS, GAPS_WRONG_PASSWORD_DELAY_SECONDS).
- The eval script still never writes to question_log (it calls `answer_question()`, which
  doesn't log; only `views/chat.py` does). Its rewrite wrapper now passes extra kwargs on.
- Tested locally 2026-12-05: covered + not-covered question logged with all fields; thumbs
  down + comment saved; both appear on the Gaps page with the comment; a wrong password
  shows only "Wrong password." (question_log ids 2 and 3 are these test rows).
Phase 7 session 3 done — auto-ingest: `.github/workflows/ingest.yml` runs
`uv run python -m rag.ingest` on every push to main that changes `handbook/**`, and
manually from the Actions tab (workflow_dispatch). Secrets: VOYAGE_API_KEY, SUPABASE_URL,
SUPABASE_SERVICE_KEY (GitHub Actions secrets). Same script as a local ingest, so it
deletes retired rules and uses the config.py batching/pause/retries (2 Voyage requests,
60s pause; a run takes ~1.5 min). One ingest at a time (concurrency group, a newer push
waits rather than cancels); 15-min timeout. Any error → non-zero exit → red run → GitHub
emails the owner; an empty handbook now also exits with an error. Tested 2026-12-05:
reworded CO-1.1 → run green, live DB had the new text; reverted → run green, original
text back (76 rules, 0 deleted both times).
Phase 7 done.
Phase 6 session 1 done — dev set expanded to 30 (D16–D30 added, 2026-12-06; all expected
rule IDs exist in the handbook) and baseline run twice (`results/2026-12-06_0030_dev` and
`_0040_dev`, no assistant change). Both runs identical on quality: D01–D15 15/15,
D16–D30 14/15 (only failure D24 both times: RN-1.5 not retrieved, so the model labels it
"route" and never says discounts are rent-only), per category direct 10/10, connected
9/10, route 4/4, not_covered 6/6; retrieval hit 22/24 (misses: D12, D24). Total latency
p95 5.1s (run 1) / 25.0s (run 2: 20 of 30 searches waited 20s on a Voyage rate limit
because the runs were back to back), so the p95 average 15.0s is inflated; p50 3.6s in
run 1. Pipeline ≈ $0.00047/question, grading ≈ $0.0027. D30 (Wi-Fi speed) passed the
cut-off at 0.475 but the model said not covered.
Eval upgrades (2026-12-06): `run_eval.py` now reports MRR (1 / rank of the first expected
rule in the retrieved top 5, "A|B" alternatives count, 0 if missing) overall and per
category next to retrieval hit rate; times Voyage rate-limit waits from outside (wraps
`clients.voyage`) and reports retrieval, answer and total latency with and without them;
and waits until `EVAL_PAUSE_BETWEEN_RUNS_SECONDS` (60) have passed since the newest
results file before starting. Baseline v2 (`results/2026-12-06_0129_dev`): 29/30 (D24
again), hit 22/24, MRR 0.833, total p50 3.6s / p95 6.1s, no rate-limit waits. Baseline
numbers and every experiment are logged in `docs/decisions.md`.
Phase 6 session 2 done — follow-up set `eval/followup_set.csv` (F01–F06, 2026-12-06):
each row has one earlier turn (history_question / history_answer) that `run_eval.py
followup` passes to `answer_question()` as history, shaped like `views/chat.py`'s, so the
rewrite runs for real (answer.py unchanged; the eval wraps `answer._call_rewrite` from
outside to record the rewrite's tokens/errors). Each result saves the rewritten (searched)
question and whether it was rewritten or fell back; the summary has a rewrites table.
Rewrite cost is now included in the pipeline cost. Follow-up results are reported on their
own, not in the dev pass rate. Baseline (`results/2026-12-06_0144_followup`, `_0147`):
6/6 and 5/6 (avg 92%), hit 5/5 and 4/5, MRR 0.80 / 0.50, total p95 7.2s / 5.7s. Only
failure: F01 in run 2, where the rewrite took longer than its 1.5s timeout so "And for
the whole day?" was searched as typed and refused; rewrite p95 ≈ 1.45s, right at the cap.
Phase 6 experiment 1 KEPT (2026-12-06) — rewrite: `REWRITE_TIMEOUT_SECONDS` 1.5 → 2.0
(30 rewrite-only calls via `eval/measure_rewrite.py`: p95 1.39s, max 1.53s; 1/30 over
1.5s, 0/30 over 2s). On a rewrite failure/timeout, `standalone_question()` now returns the
previous question + the follow-up joined, instead of the follow-up alone; first questions
(no history) return before this, so the dev set is unaffected and wasn't rerun.
`run_eval.py --force-fallback` skips the rewrite to test the fallback: old 4/6, new 6/6.
Normal follow-up runs: 6/6 twice (baseline avg 92%), hit 5/5, MRR 0.80 (was 0.65), total
p95 6.4s (was 6.5s). In the pipeline the rewrite is slower than alone (p95 ~1.9s), so a
2s timeout still falls back now and then; the joined fallback covered it. Details in
`docs/decisions.md`.
Voyage Usage Tier 1 since 2026-12-06 (payment method added): eval questions 1s apart (was
21s), 5s pause between eval runs (was 60s), 2s between ingest requests (was 60s); retries
unchanged. All in `rag/config.py`.
Experiment 1 follow-up (branch `exp/rewrite-timeout`, merged 2026-12-06):
REWRITE_TIMEOUT_SECONDS 2.0 → 2.5. The standalone timing ran calls back to back on a warm
connection; in the pipeline each rewrite usually starts cold (p95 ~1.9s). Follow-up set
6/6, no rate-limit waits, all 6 rewritten (two took 2.00s and 2.05s).
Rank diagnostic (`eval/diagnose_ranks.py`, read-only; `results/2026-12-06_1219_dev_rank_
diagnostic.md`): for answerable dev questions with an expected rule not ranked 1st, shows
vector / keyword / fused rank among the 20+20 hybrid candidates, cosine, and the rules
ranked above it. In D02, D20 (MR-1.1), D23, D24 and D25 (TE-1.6) the expected rule is
1st or 2nd by vector but pushed down by the keyword list, whose any-word query rewards
common words ("client", "renew"). D24: RN-1.5 is a candidate (vector 2nd, cosine 0.351)
but 32nd of 60 keyword matches, so fused 10th, outside the top 5. D12: CO-5.2 isn't a
candidate (vector 29th); AP-1.4 is fused 28th.
Ingest sends the whole handbook in 1 Voyage request since 2026-12-06
(EMBED_BATCH_MAX_TOKENS 100_000; was 9_000 → 2 requests).
Phase 6 experiment 2 KEPT (branch `exp/weighted-fusion`, merged 2026-12-06) — weighted
fusion: the app now calls `hybrid_search_v2` (`sql/005_hybrid_search_v2.sql`, run in
Supabase; the old `hybrid_search` still exists, unused). Fused score =
VECTOR_WEIGHT/(60+vector rank) + KEYWORD_WEIGHT/(60+keyword rank), 1.0 / 0.25 in config
(function name in HYBRID_SEARCH_FUNCTION). Reason: Postgres ts_rank has no rare-word
weighting (unlike BM25), so common words like "client" buried rules vector search ranked
1st/2nd. A rule named by ID in the question is always returned 1st (named flag ordered
first; `eval/check_named_rules.py` checks 3 questions × weights 1.0/0.5/0.25, 9/9).
Dev (2 runs each): 29/30 both settings (D24 still fails: RN-1.5 isn't in the keyword
top 20, fused 10th), hit 22/24, MRR 0.833 → 0.837 (0.5) / 0.889 (0.25); per category at
0.25 direct 0.95, connected 0.90, route 0.71; p95 excl. waits 5.87s (baseline 6.14s).
Follow-up 6/6 ×2 at both weights, MRR 0.80. D06 dropped 1st → 2nd (still passes).
`run_eval.py` adds seconds to the result file name if the minute's file exists.
Phase 6 experiment 3 KEPT (branch `exp/reranker`, merged 2026-12-06) — reranker:
`hybrid_search_v2` returns its fused top 20 (RERANK_CANDIDATES), Voyage `rerank-3-lite`
(RERANK_MODEL) re-orders them, top 5 used, then Related rules (max 8). The 0.4 cut-off
still uses the raw cosine of the fused top 5 and runs before reranking; named rules are
not reranked and stay 1st; if reranking fails the fused order is used. `clients.rerank`
retries like embed. question_log cost_usd now includes the rerank; search_ms includes it.
Eval reports rerank p50/p95 and rerank tokens/cost; retrieval hit/MRR use the reranked
top 5 (`AnswerResult.retrieved`). Dev (2 runs): 29/30 both (D24: RN-1.5 now ranked 1st
and the answer says "rent only", but labelled "route"), hit 22 → 23/24, MRR 0.889 →
0.938 (route 0.71 → 1.00); total p95 excl. waits 5.87 → 7.37s (kept via the "improves
quality, under 8s" exception; rerank ~0.5s p50 / ~1s p95); cost $0.00047 → $0.00054.
Follow-up 6/6 ×2, MRR 0.80 → 1.00. Named-rule check 9/9 after reranking.
Phase 6 experiment 4 DROPPED (branch `exp/route-definition`, not merged): "answer" =
handbook settles it incl. a definite no, "route" = approval needed and outcome open. D24
passed, but D12 flipped route → answer in both runs (same shape as D24: CO-3.3 is a
definite no), so the route guard dropped it. Multi-query retrieval and a calculator tool
were considered and not attempted (reasons in `docs/decisions.md`).
Dev set label correction (2026-12-06): D24 answer → route (RN-1.4: client conditions
renewal on price), expected IDs "RN-1.5; RN-1.4|CO-5.2", must_contain "rent only; Centre
Manager"; no other row changed, test set untouched. `eval/regrade.py` re-grades saved
results against the current CSV without re-running answers (writes `_regraded` files).
New baseline = Experiment 3 re-graded (`results/2026-12-06_1708_dev_regraded`,
`_1711_dev_regraded`): dev 30/30 ×2, hit 23/24, MRR 0.938, p95 7.37s; follow-up 6/6 ×2.
Calculator note: one arithmetic slip seen (D21, Exp 4 run 1), not acted on.
Phase 6 experiment 5 (branch `exp/contextual-retrieval`, not merged): generated context
instead of the hand-written "Applies when" lines, tested in isolation (`chunks_exp` table +
`hybrid_search_v3`, `sql/006_chunks_exp.sql`, run in Supabase; `rag.ingest --experiment
B|C` writes only there; live `chunks` untouched). B (lines stripped, nothing added): 29/30
×2, D24 wrongly refused (best cosine 0.373 < 0.4). C (Haiku 1–2 sentence context per rule,
file cached, prepended to embedded + keyword text; answer step gets rule text only):
30/30 ×2, hit 23/24, MRR 0.958 (A 0.938), follow-up 6/6 ×2; ingest $0.0095. C passes its
keep rule (review: `docs/context_review.md`, FA-1.1/AP-1.2 regenerated after a general
prompt fix).
Experiment 5 SWITCHED LIVE (2026-12-07, blue-green, merge `565e81f`): the live app reads
`chunks_v2` via `hybrid_search_v4` (`sql/007_chunks_v2.sql`; config CHUNKS_TABLE /
HYBRID_SEARCH_FUNCTION). The 76 "Applies when" lines are gone from handbook/*.md; each
rule's generated context is stored in `chunks_v2` (context, context_key = hash of rule
text, model, prompt version). `rag.ingest` (and auto-ingest, which now has the
NORTHGATE_ANTHROPIC_KEY GitHub secret) reuses a stored context while the rule text is
unchanged, generates only new/changed ones (`--regenerate IDs` to force), prints them,
and fails before writing if generation fails. Owner's decision: no hand review of
contexts; judged by evals, Gaps page and thumbs-down. Switch push's auto-ingest: green,
0 generated / 76 reused. Post-switch on main: named check 9/9; dev 30/30 and 29/30 (D21
arithmetic slip, AED 4,000 × 12 = 480,000; 2nd time in 11 runs, not acted on), hit 23/24,
MRR 0.958, dev p95 4.50s; follow-up 6/6 ×3, pooled 18 questions p50 4.69s / p90 5.50s /
p95 5.65s (under 8s). (Rollback was possible until Phase 8; see below.)

Phase 6 closed 2026-12-07. Known limitation recorded in `docs/decisions.md`: arithmetic
in answers is unreliable (D21 wrong 2 of 11 runs, both ×10); a calculator tool would fix
it, deliberately not built.
Phase 8 session 1 done (2026-12-07) — the single test-set run (`--final`, results
`results/2026-12-07_1838_test`), on main `5b2af67`, test_set.csv unchanged since
`f3ba55f`. **25/30 (83%)**: direct 12/13, connected 3/7, route 4/4, not_covered 6/6;
correct refusals 6/6, wrongly refused 2/24; retrieval hit 22/24, MRR 0.875; total p50
3.25s / p95 4.81s; pipeline $0.00046/question. Failures: T04 and T19 search (T04's rule
ranked 1st but cosine 0.326 under the 0.4 cut-off; T19's rules not in the top 5), T13
and T14 labelling (correct content, labelled route instead of answer), T18 wording (correct
answer, CO-3.2 not cited). No arithmetic failure. Dev was 30/30; the gap is tuning on dev
plus the known cut-off and answer/route weaknesses (details in `docs/decisions.md`).
Nothing was changed because of the run. The test set has now been used: never run it again.
Phase 8 session 2 done (2026-12-07) — old tables dropped: `sql/008_drop_old_tables.sql`
(run by the owner) removed `chunks`, `chunks_exp`, `hybrid_search`, `hybrid_search_v2`,
`hybrid_search_v3` and the unused `match_chunks`. The keep-alive workflow now reads
`chunks_v2` (tested green before the drop); `sql/schema.sql` is marked historical. Verified
from the app: old objects not found, `chunks_v2` 76 rules, live answers work. **No
rollback any more**: `chunks_v2` + `hybrid_search_v4` is the only rules table and search.
Phase 8 session 3 done (2026-12-07) — README and docs, no code changes: `README.md`
(what it is, Mermaid diagrams of the question path and ingest checked against
`rag/answer.py`, test results, experiments table, limitations, next steps, production
features, local setup; live demo link is a placeholder), `docs/production.md` (production
features in detail), `docs/decisions.md` retitled "Decisions log" with a contents list, a
"Before Phase 6" section (Phase 5 baseline, labelling and grading fixes), stale
"not switched / stays labelled answer" lines updated, sections in chronological order.

Experiment 6 (2026-12-10/11): new frozen `eval/short_set.csv` (S01–S15, 10 covered / 5
not; `run_eval.py short`; worded more fully than real staff messages, so the baseline
already passed 15/15). (a) cosine cut-off 0.3 DROPPED (`exp/rerank-gate-a`, unmerged).
(b) KEPT as an owner exception to the keep rule (merged): every fused candidate (40) is
reranked BEFORE the gate, and "not covered" = top rerank score < RERANK_GATE 0.5 (chosen
from dev + calibration only, `eval/rerank_scores.py`); the 0.4 raw-cosine cut-off is
only the fallback when reranking fails; named rule IDs skip the gate. No measured gain;
kept for the margin (S07 0.017 → 0.369) at +12% cost and +0.88 s dev p95. Details in
`docs/decisions.md`.

## Next

Phase 8 done, README and docs included; live demo URL in README.md
(https://northgate-assistant-production.up.railway.app, 2026-12-11). Experiment 6 merged.
Nothing else planned; the project is finished unless the owner starts new work.
