# Northgate Assistant

An internal staff knowledge assistant (RAG) for **Northgate Workspace**, a fictional
business centre in ADGM (Abu Dhabi Global Market). Staff ask questions in a chat; the
assistant answers from the company handbook and cites the rule IDs it used.

**Live demo:** [northgate-assistant-production.up.railway.app](https://northgate-assistant-production.up.railway.app) · Stack: Python 3.12, Streamlit, Claude Haiku 5.5,
Voyage `voyage-4-lite` embeddings and `rerank-3-lite`, Supabase (Postgres + pgvector +
full-text search), Railway, GitHub Actions.

## 1. What it is

The handbook ([`handbook/`](handbook/), 11 files, 76 rules) was written from my experience
working at a business centre: leasing, renewals, onboarding, billing and collections,
termination, meeting rooms, front desk, facilities, compliance and approvals. Each rule has
an ID (e.g. `RN-1.5`), the rule itself, exceptions, who approves, related rules and an
effective date.

For each question the assistant returns one of three behaviours:

- **answer**: the handbook settles it; the answer cites every rule ID it uses.
- **route**: the staff member is asking whether they can do or agree to something that is
  someone else's decision (an approval, a discount, an exception, money). The answer says
  who decides and what to tell the client in the meantime.
- **not_covered**: the handbook doesn't answer it. The assistant says so and points to the
  Centre Manager (rules `CO-5.2` / `AP-1.4`) instead of guessing.

Unanswered questions and thumbs-down answers are logged and listed on a password-protected
**Gaps** page, so the handbook owner can see what is missing.

## 2. Architecture

### Question path

The order below is the order of [`rag/answer.py`](rag/answer.py) `answer_question()`. All
numbers are in [`rag/config.py`](rag/config.py).

```mermaid
flowchart TD
    Q[Staff question + last 3 turns] --> R{Earlier turns<br/>in this chat?}
    R -- no --> E
    R -- yes --> RW["Follow-up rewrite (Haiku)<br/>into a standalone question<br/>timeout 2.5 s; on failure: previous question + this one"]
    RW --> E["Embed question (voyage-4-lite)"]
    E --> H["Hybrid search in Postgres (hybrid_search_v4)<br/>vector top 20 + keyword top 20<br/>weighted RRF: 1.0 / (60 + vector rank) + 0.25 / (60 + keyword rank)<br/>rules named by ID in the question always first"]
    H --> RR["Rerank all fused candidates (up to 40, rerank-3-lite), keep top 5<br/>named rules stay first, not reranked<br/>on failure: fused order"]
    RR --> C{"Rule ID named in the question?<br/>or top rerank score ≥ 0.5?<br/>(on rerank failure: best raw cosine in fused top 5 ≥ 0.4)"}
    C -- no --> NC["not_covered<br/>fixed message, no model call"]
    C -- yes --> REL["Add rules from their 'Related:' lines<br/>max 8 rules in total"]
    REL --> A["Answer (Haiku 5.5, structured output)<br/>rules and question in tags, treated as data<br/>reply: off_topic, behaviour, answer text"]
    A --> OUT["AnswerResult: behaviour, answer,<br/>cited rule IDs (only IDs of real rules kept),<br/>retrieved rules, timings, tokens, cost"]
```

Notes on the order:

- The rewrite runs only when the chat has earlier turns; a chat's first question goes
  straight to search.
- Named rule IDs are handled twice: the SQL function orders a named rule first, and
  `answer_question()` also fetches named rules directly, so a question like "What does
  BI-3.2 say?" is never refused by the cut-off and its rule is never reranked away.
- The "not covered" gate looks at the **top rerank score** over every fused candidate
  (Experiment 6), so the reranker runs on every question; refused questions cost one
  embedding, one search and one rerank call, but no model call. If the rerank call fails,
  the older gate is used: the highest raw cosine similarity among the fused top 5 ≥ 0.4.
- After reranking, rules listed in the top rules' `Related:` lines are added (up to 8
  rules in total). This step is how connected questions get the second rule they need.
- `not_covered` can also come from the model: it may decide the retrieved rules don't
  answer the question. An `off_topic` flag in the reply returns a fixed message.

### Ingest

```mermaid
flowchart LR
    MD["handbook/*.md<br/>one rule per '## ID Title'"] --> P[Parse rules]
    P --> K{"Rule text hash<br/>matches stored context?"}
    K -- yes --> REUSE[Reuse stored context]
    K -- no --> GEN["Haiku writes 1–2 sentences:<br/>which situations / questions the rule covers<br/>(whole handbook file as cached prompt)"]
    REUSE --> EMB["Embed context + rule text<br/>(1 Voyage request)"]
    GEN --> EMB
    EMB --> DB["Upsert into chunks_v2<br/>keyword index on title + context + rule text<br/>delete rules no longer in the handbook"]
```

- The generated context is used only for retrieval (embedding and keyword index). The
  answer step receives the rule text alone.
- It replaced hand-written "Applies when" lines that used to be in every rule
  (Experiment 5 below).
- **Auto-ingest:** [`.github/workflows/ingest.yml`](.github/workflows/ingest.yml) runs the
  same ingest on every push to `main` that changes `handbook/**`. If generating any
  context fails, nothing is written and the run goes red.

## 3. Results

### Final test set (run once, on the version before Experiment 6)

30 held-out questions in [`eval/test_set.csv`](eval/test_set.csv), frozen before any tuning
and run exactly once on 2026-12-07
([`results/2026-12-07_1838_test_summary.md`](results/2026-12-07_1838_test_summary.md)).

| | Result |
|---|---|
| **Pass rate** | **25/30 (83%)** |
| direct (one rule answers it) | 12/13 |
| connected (needs two or more rules) | 3/7 |
| route (should be passed to the decision-maker) | 4/4 |
| not_covered (should be refused) | 6/6 |
| Covered questions wrongly refused | 2/24 (T04, T19) |
| Retrieval hit (all expected rules in top 5) / MRR | 22/24 / 0.875 |
| Total latency p50 / p95 | 3.25 s / 4.81 s |
| Pipeline cost per question | $0.00046 |

**These are the results of the previous version** (raw-cosine cut-off 0.4, main
`5b2af67`). Experiment 6 (the rerank gate, below) was added after this final test and has
**not been re-measured on a held-out set**: the test set is used up, and the 25/30 above
does not describe the current gate. Since the change it has only been checked on the dev,
calibration and short sets (all 100%, the same as before it) and by a live spot check.

A question passes only if the behaviour matches, every expected rule ID is cited, no
cited ID is invented, and the facts it must (and must not) contain are judged correct by
Claude Sonnet 5.5 ([`eval/run_eval.py`](eval/run_eval.py)).

**Dev vs test:** the dev set scored 30/30 and 29/30 on the final configuration, but it
was used to choose and judge every experiment (plus one relabelled question and one
grading change), so it overstates accuracy; the test set's 25/30 is the unbiased number.

**Safety results:** all 6 questions the handbook doesn't cover were refused, all 4
questions that need someone else's decision were routed, and no answer contained an
invented rule ID (0 of 30). The 5 failures are 2 wrong refusals, 2 labelled "route" when
"answer" was expected (content correct), and 1 correct answer missing a second citation.
Details: [`docs/decisions.md` → Phase 8](docs/decisions.md#phase-8-final-test-set-run-2026-12-07--2530-83).

### Eval sets

| Set | Rows | Used for |
|---|---|---|
| [`eval/dev_set.csv`](eval/dev_set.csv) | 30 (15 until 2026-12-06) | tuning; every experiment judged on two runs |
| [`eval/followup_set.csv`](eval/followup_set.csv) | 6 | follow-up questions with one earlier turn; rewrite runs for real |
| [`eval/calibration_set.csv`](eval/calibration_set.csv) | 8 | not-covered questions for the cut-off / gate |
| [`eval/short_set.csv`](eval/short_set.csv) | 15 | short staff questions (10 covered, 5 not), added for Experiment 6 |
| [`eval/test_set.csv`](eval/test_set.csv) | 30 | final check only, run once |

## 4. How it was improved

Experiments ran one at a time on their own branch, two dev runs each, against a written
keep rule: dev pass rate doesn't drop, retrieval hit rate or MRR improves (or latency/cost
drops with no quality loss), p95 latency rises by at most 1 s (unless quality improves and
p95 stays under 8 s), and the follow-up pass rate doesn't drop. Full numbers for each are
in [`docs/decisions.md`](docs/decisions.md).

| Change | Result | Numbers | Reason |
|---|---|---|---|
| Labelling fix (prompt + reply schema; model may return not_covered) | Kept | dev 11/15 → 14/15 ([baseline](results/2026-12-05_1758_dev_summary.md), [after](results/2026-12-05_1859_dev_summary.md)) | Baseline failures were mostly wrong answer/route labels, not wrong content. |
| 1. Rewrite timeout 1.5 → 2.0 s (later 2.5 s); fallback joins previous + current question | Kept | follow-up 92% → 100%, MRR 0.65 → 0.80; forced fallback 4/6 → 6/6 | Slow rewrites fell back to "And for the whole day?" alone, which was refused. |
| 2. Weighted fusion (keyword weight 0.25) | Kept | dev 29/30 = 29/30, MRR 0.833 → 0.889, p95 6.14 → 5.87 s | Postgres `ts_rank` has no rare-word weighting, so common words ("client") pushed down rules vector search ranked 1st–2nd. |
| 3. Reranker (`rerank-3-lite` over fused top 20) | Kept | hit 22 → 23/24, MRR 0.889 → 0.938 (route 0.71 → 1.00), p95 5.87 → 7.37 s, cost $0.00047 → $0.00054 | Better ranking; latency rise allowed by the "quality up, p95 under 8 s" clause. |
| 4. Stricter answer/route definition (definite no = answer) | Dropped | dev 28/30, 29/30; fixed D24 but flipped D12 route → answer in both runs | Two dev labels pulled opposite ways for the same kind of question. D24 was then relabelled route (logged as a label correction). |
| 5. Generated retrieval context instead of hand-written "Applies when" lines | Kept, live | stripped only (B): 29/30, D24 wrongly refused; generated (C): 30/30 ×2, MRR 0.938 → 0.958; ingest $0.0095 | Removes 76 hand-written lines with no quality loss. |
| 6. Gate "not covered" on the top rerank score (0.5) instead of raw cosine (0.4) | Kept as an owner exception | short 15/15, dev 30/30, calibration 8/8 before and after; cost $0.00051 → $0.00057, dev p95 4.41 → 5.29 s | No measured gain (the short set was worded more fully than real messages, so the baseline already passed); kept for the safety margin on short questions (S07: 0.017 above the old cut-off, 0.369 above the new gate). A lower cosine cut-off (0.3) was dropped. |
| Multi-query retrieval | Not attempted | — | Hit already 23/24; would add a model call when p95 was ~7.4 s against an 8 s budget. |
| Calculator tool | Not attempted | — | One arithmetic slip at the time; see limitations. |

## 5. Known limitations

- **The similarity cut-off wrongly refuses some answerable questions.** T04 ("What's the
  extension for IT?"): the right rule was ranked 1st, but its raw cosine was 0.326, under
  0.4, so the question was refused before the model saw it. T19 ("The AC in a client's
  office is freezing, who do I call?"): best cosine 0.371; "AC freezing" didn't match the
  rule's "air conditioning too hot or too cold". The Phase 5 baseline already showed no
  raw cosine value separates covered from not-covered cleanly (covered 0.428–0.620,
  one not-covered question at 0.449), and short or colloquial questions sit near it.
  These are test-set results with the old cosine cut-off; since Experiment 6 the gate is
  the top rerank score, which separates short questions more widely but has not been
  measured on a held-out set.
- **Answer vs route labelling.** T13 and T14 gave the right guidance with the right rules
  but were labelled "route" instead of "answer", because the governing rule mentions an
  approval step. Experiment 4 tried to fix this boundary on dev and was dropped.
- **Arithmetic.** D21 (10% commission on AED 4,000/month for a year) was off by a factor
  of 10 in 2 of 11 runs (AED 4,000 × 12 computed as 480,000). Staff should check any
  figure the assistant calculates against the cited rule.

## 6. What I'd do next

- **Measure the rerank gate on real short messages**: collect abbreviated questions from
  the Gaps page and thumbs-down rows into a new held-out set (the test set has been used
  and the short set turned out too fully worded).
- **A calculator tool** the model calls for arithmetic, so figures like D21's are computed,
  not generated.
- **Clearer labelling guidance** for the answer/route boundary, with examples of a process
  that contains an approval step (answer) versus a request that needs one (route), checked
  against both D12/D24-style questions before keeping.

## 7. Production features

Summary; details in [`docs/production.md`](docs/production.md).

- **Usage limits**, checked before any model call: 500 characters per question, 20
  questions per browser session, 100 per hour and 500 per day across all visitors (one
  locked Supabase function checks and records). Answers capped at 600 tokens.
- **Failure handling:** 20 s timeout and 2 retries on every Voyage, Supabase and Claude
  call; reranker failure falls back to fused order; rewrite failure falls back to the
  joined question; anything else shows a generic "unavailable" message and is logged
  server-side.
- **Prompt injection:** handbook rules and the question go inside tags and the system
  prompt says both are data; those tag names are stripped from questions; off-topic
  questions get a fixed reply.
- **Logging and Gaps page:** every question is logged (question, rewrite, retrieved rules
  with similarity, answer, per-stage latency, tokens, cost, feedback; no IPs or names).
  The `/gaps` page lists not_covered and thumbs-down rows with CSV export, behind a
  password.
- **Feedback:** thumbs up/down under every answer, optional 300-character comment after a
  thumbs down.
- **Auto-ingest** on handbook pushes (GitHub Actions) and a daily **keep-alive** query so
  the free Supabase project doesn't pause.
- **Keys** only in `.env` (gitignored), Railway Variables and GitHub Actions secrets; the
  Anthropic key is read from `NORTHGATE_ANTHROPIC_KEY`. Tables have row-level security on
  with no policies, so only the server-side service key can read them.
- **Cost:** $0.00046 per question on the test set, before Experiment 6 (Haiku answer +
  Voyage embedding and rerank; follow-ups add a rewrite call); a full context
  regeneration at ingest ≈ $0.01. Since Experiment 6 the reranker runs on **every**
  question, including refused ones, over up to 40 rules instead of 20 (eval runs, list
  price): a refused question went from ≈ $0 (one embedding) to ≈ $0.00010 (one rerank
  call); a rerank call from $0.000070 to $0.000099; an answered question from $0.00058 to
  $0.00061; the dev set average from $0.00051 to $0.00057 (+12%). Voyage's first 200M
  rerank tokens are free, so the rerank part is not billed yet.

## 8. Running it locally

Requirements: Python 3.12, [uv](https://docs.astral.sh/uv/), a Supabase project, an
Anthropic API key and a Voyage API key.

1. Install dependencies:

   ```bash
   uv sync
   ```

2. Copy `.env.example` to `.env` and fill in `NORTHGATE_ANTHROPIC_KEY`, `VOYAGE_API_KEY`,
   `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` and `GAPS_PASSWORD` (the Gaps page stays locked
   if it is unset).

3. In the Supabase SQL editor, run `create extension if not exists vector;`, then
   [`sql/007_chunks_v2.sql`](sql/007_chunks_v2.sql) (rules table and search function),
   [`sql/003_usage_limits.sql`](sql/003_usage_limits.sql) and
   [`sql/004_question_log_details.sql`](sql/004_question_log_details.sql) (question log
   and limits). The other files in `sql/` are migration history.

4. Ingest the handbook (generates the 76 contexts on the first run, ≈ $0.01):

   ```bash
   uv run python -m rag.ingest
   ```

5. Start the app (Chat page, and Gaps at `/gaps`):

   ```bash
   uv run streamlit run app.py
   ```

6. Optional, run the evals (dev, follow-up or calibration; the test set has been used and
   is not meant to be run again):

   ```bash
   uv run python eval/run_eval.py dev
   ```

   Results are written to `results/<date>_<time>_<set>.json` and `_summary.md`.

## Repository map

| Path | Contents |
|---|---|
| `app.py`, `views/` | Streamlit entry point, Chat and Gaps pages |
| `rag/answer.py` | the question path above |
| `rag/ingest.py`, `rag/contexts.py` | ingest and generated contexts |
| `rag/limits.py`, `rag/question_log.py` | usage limits, logging, feedback |
| `rag/config.py` | every model name, threshold and limit |
| `handbook/` | the 76 rules |
| `eval/` | eval sets and scripts |
| `results/` | every eval run (JSON + summary) |
| `sql/` | Supabase migrations |
| `docs/decisions.md` | every experiment and decision, with numbers |
| `docs/production.md` | production features in detail |
