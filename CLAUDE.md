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
  assistant always cites rule IDs.
- Explain what you built in plain English at the end of each task, so the owner can
  understand it.
- `eval/test_set.csv` is frozen: never edit it and never run it until the owner says so.
  Only `eval/dev_set.csv` and `eval/calibration_set.csv` are used for tuning.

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
Next: Phase 5 — the eval script.
