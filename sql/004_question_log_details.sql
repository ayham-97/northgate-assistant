-- Northgate Assistant — migration 004: answer details and visitor feedback
-- Paste this into the Supabase SQL editor and run it, AFTER 003_usage_limits.sql.
-- Safe to re-run: every statement uses IF NOT EXISTS / OR REPLACE.
--
-- Adds to each question_log row everything needed to understand an answer
-- afterwards, plus the visitor's thumbs up / down and optional comment.
-- No IP addresses or names are stored: only the random per-tab session_id.
-- RLS stays on with no policies (migration 003), so only the server can read it.

-- 1. Answer details, filled in by the app right after answering.
alter table question_log
    add column if not exists rewritten_query  text,         -- follow-up rewritten into a standalone question; null if not rewritten
    add column if not exists retrieved        jsonb,        -- [{"rule_id": "BI-3.2", "similarity": 0.53}, ...] from hybrid search, raw vector similarity
    add column if not exists answer           text,         -- the text shown to the visitor
    add column if not exists rewrite_ms       int,          -- latency per stage, milliseconds
    add column if not exists search_ms        int,
    add column if not exists answer_ms        int,          -- null when no model call (similarity cut-off)
    add column if not exists input_tokens     int,          -- Claude tokens: rewrite + answer
    add column if not exists output_tokens    int,
    add column if not exists cost_usd         numeric(10, 6),
    add column if not exists model            text;         -- answer model; null when no model call

-- 2. Visitor feedback, empty until the visitor clicks.
alter table question_log
    add column if not exists feedback          text,
    add column if not exists feedback_comment  text,
    add column if not exists feedback_at       timestamptz;

-- Only 'up' / 'down' (or empty), and comments of at most 300 characters
-- (FEEDBACK_COMMENT_MAX_CHARS in rag/config.py; the app enforces it too).
alter table question_log drop constraint if exists question_log_feedback_check;
alter table question_log add constraint question_log_feedback_check
    check (feedback is null or feedback in ('up', 'down'));

alter table question_log drop constraint if exists question_log_feedback_comment_check;
alter table question_log add constraint question_log_feedback_comment_check
    check (feedback_comment is null or char_length(feedback_comment) <= 300);

-- 3. The Gaps page reads not_covered questions and thumbs-down answers, newest first.
create index if not exists question_log_gaps_idx on question_log (created_at desc)
    where behaviour = 'not_covered' or feedback = 'down';
