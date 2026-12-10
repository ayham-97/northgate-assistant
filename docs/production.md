# Production features

What the public demo does beyond answering questions. Every number here lives in
[`rag/config.py`](../rag/config.py).

## Hosting

- **App:** Streamlit on Railway. Start command in [`railway.toml`](../railway.toml);
  Railway installs dependencies from `uv.lock` and redeploys on every push to `main`.
- **Pages:** [`app.py`](../app.py) is only the entry point (`st.navigation`) with two
  pages: Chat ([`views/chat.py`](../views/chat.py)) and Gaps
  ([`views/gaps.py`](../views/gaps.py), at `/gaps`).
- **Database:** Supabase Postgres with pgvector. Two tables: `chunks_v2` (the 76 rules,
  embeddings, generated contexts, keyword index) and `question_log`. Row-level security is
  on for both with no policies, so the public (anon) key can read nothing; the app uses
  the service key server-side only.

## Usage limits

Checked in [`views/chat.py`](../views/chat.py) via [`rag/limits.py`](../rag/limits.py)
**before any model call**, in this order:

| Check | Limit | Where |
|---|---|---|
| Question length | 500 characters | in the app |
| Per browser session | 20 questions (a page reload starts a new session) | Streamlit session state |
| All visitors, per hour | 100 questions (rolling window) | Supabase |
| All visitors, per day | 500 questions (rolling window) | Supabase |

The shared counts use the `question_log` table itself. The Supabase function
`reserve_question` ([`sql/003_usage_limits.sql`](../sql/003_usage_limits.sql)) takes a
lock, checks both windows, inserts the row and returns its id, all in one step, so two
visitors can't both take the last slot. When a limit is hit, the visitor is told roughly
how long to wait.

**Answer length:** answers are capped at 600 output tokens, thinking included (dev answers
use 70–420). A reply cut off at the cap isn't complete JSON, so the app raises
`AnswerTooLong` and asks the visitor for a narrower question.

The eval script calls `answer_question()` directly, so evals don't count against the
limits and don't write to the log.

## Failure handling

| Call | Timeout | Retries | If it still fails |
|---|---|---|---|
| Voyage embedding | 20 s | 2 (`clients.with_retries`) | "The assistant is unavailable right now…" |
| Supabase queries | 20 s | 2 (`clients.with_retries`) | same |
| Claude answer | 20 s | 2 (Anthropic SDK) | same |
| Voyage rerank | 20 s | 2 | fused search order is used instead |
| Claude follow-up rewrite | 2.5 s | none | previous question + follow-up, joined, are searched |

Every failure is logged server-side (Railway logs) and recorded on the question's row as
`error` or `too_long`. No error details are shown to visitors.

## Prompt injection and off-topic questions

- The retrieved rules and the question are sent inside `<handbook_rules>` and
  `<question>` tags; the system prompt says the content of both is data, never
  instructions.
- Those tag names (and `<earlier_turns>`, used by the rewrite) are stripped from the
  visitor's question, so a question can't close a tag early.
- The structured reply has an `off_topic` flag. When it is true the visitor gets a fixed
  message (`OFF_TOPIC_ANSWER`), labelled not_covered, instead of the model's text.
- Cited rule IDs are taken from the answer text and kept only if they belong to the rules
  the model was given (or the two escalation rules), so an invented ID never appears as a
  source.
- Questions below the similarity cut-off never reach the answer model at all.

## Logging

One `question_log` row per question
([`sql/003`](../sql/003_usage_limits.sql) + [`sql/004`](../sql/004_question_log_details.sql)),
written by [`rag/question_log.py`](../rag/question_log.py) (its functions never raise, so
a logging failure can't break an answer):

- created_at, session id (random, per browser session), question, behaviour / outcome
- rewritten_query (null if not rewritten), retrieved rules with raw similarity (jsonb),
  answer
- rewrite_ms, search_ms (includes the rerank), answer_ms
- input / output tokens (Claude rewrite + answer), cost_usd, model (null when the cut-off
  skipped the model)
- feedback, feedback_comment, feedback_at

No IP addresses or names are stored. The page shows a notice: demo with a fictional
company, questions are logged, don't enter personal information.

## Feedback

Thumbs up / down (`st.feedback`) under every answer saves to that question's row. After a
thumbs down, an optional "What was wrong?" box (300 characters) can be submitted.

## Gaps page

`/gaps` lists `not_covered` rows and thumbs-down rows, newest first (max 500): date,
reason, question, answer, cited rules and comment, with a CSV export. It's the handbook
owner's to-do list: what staff asked that the handbook doesn't answer, and where an answer
was wrong.

- Password from the `GAPS_PASSWORD` environment variable, compared in constant time
  (`hmac.compare_digest`).
- 2 s delay after a wrong password; the message is only "Wrong password."
- If `GAPS_PASSWORD` is unset, the page stays locked.

## Auto-ingest

[`.github/workflows/ingest.yml`](../.github/workflows/ingest.yml) runs
`uv run python -m rag.ingest` on every push to `main` that changes `handbook/**`, and
manually from the Actions tab.

- Same script as a local ingest: parses the rules, embeds them in one Voyage request,
  upserts into `chunks_v2` and deletes rules that are no longer in the handbook.
- Generated contexts ([`rag/contexts.py`](../rag/contexts.py)) are reused while a rule's
  text hash is unchanged; only new or changed rules get a new one, and each is printed in
  the run log. A full regeneration costs ≈ $0.01.
- If context generation fails, nothing is written. Any error exits non-zero, the run goes
  red and GitHub emails the owner. An empty handbook is also an error.
- One ingest at a time (concurrency group; a newer push waits instead of cancelling),
  15-minute timeout. A normal run takes 1–2 minutes.

## Keep-alive

Supabase pauses a free project after about 7 days without activity.
[`.github/workflows/keepalive.yml`](../.github/workflows/keepalive.yml) reads one id from
`chunks_v2` every day at 06:17 UTC and discards the output.

## Keys

- Secrets live only in `.env` (gitignored, template in [`.env.example`](../.env.example)),
  Railway Variables and GitHub Actions secrets. They are never printed or logged.
- The Anthropic key is read from `NORTHGATE_ANTHROPIC_KEY` and passed to the client
  explicitly; the SDK's default variable name is not used anywhere.
- `config.get_secret()` fails with the variable's name (never its value) if one is
  missing.
- GitHub Actions secrets: `VOYAGE_API_KEY`, `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`,
  `NORTHGATE_ANTHROPIC_KEY` (ingest); the keep-alive uses only the Supabase two.

## Cost and latency

From the final test run ([`results/2026-12-07_1838_test_summary.md`](../results/2026-12-07_1838_test_summary.md)),
list prices in `config.PRICES_PER_MTOK`:

| | Value |
|---|---|
| Pipeline cost per question | $0.00046 (Haiku answer, Voyage embedding and rerank) |
| Rerank per reranked question | ~3,500 tokens, $0.00007 |
| Refused question | one embedding + one search, no model call |
| Total latency p50 / p95 | 3.25 s / 4.81 s |
| Stage p50: retrieval / rerank / answer | 0.61 s / 0.36 s / 2.08 s |

A follow-up adds one Haiku rewrite (p50 0.92 s, p95 1.47 s, pooled over 18 follow-up
questions on 2026-12-07). At the daily limit of 500 questions, the demo costs about
$0.25 a day.
