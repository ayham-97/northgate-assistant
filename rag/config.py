"""Central configuration for Northgate Assistant.

All model names, thresholds and limits live here so there is a single place to
tune the RAG pipeline. Secrets are read from the environment (see .env.example);
this module holds no secret values, only the names of the variables to read.
"""

import os

from dotenv import load_dotenv

# Load variables from .env (if present) into the environment. On Railway the
# values come from Railway Variables instead and .env simply does not exist.
load_dotenv()

# --- Secret environment variable names -------------------------------------
# The Anthropic key is deliberately read from NORTHGATE_ANTHROPIC_KEY, never
# from ANTHROPIC_API_KEY.
ANTHROPIC_KEY_ENV = "NORTHGATE_ANTHROPIC_KEY"
VOYAGE_KEY_ENV = "VOYAGE_API_KEY"
SUPABASE_URL_ENV = "SUPABASE_URL"
SUPABASE_SERVICE_KEY_ENV = "SUPABASE_SERVICE_KEY"
# Password for the Gaps page (the handbook owner's to-do list). If it isn't
# set, the Gaps page stays locked for everyone.
GAPS_PASSWORD_ENV = "GAPS_PASSWORD"


def get_secret(name: str) -> str:
    """Return a required secret from the environment or raise a clear error.

    Never log or print the returned value.
    """
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(
            f"Missing required environment variable {name!r}. "
            f"Set it in .env (local) or Railway Variables (hosted)."
        )
    return value


# --- Models ----------------------------------------------------------------
# Claude model used to generate answers.
ANSWER_MODEL = "claude-haiku-5-5"

# Voyage model used to embed handbook chunks and user queries.
EMBEDDING_MODEL = "voyage-4-lite"

# Dimension of the embedding vectors produced by EMBEDDING_MODEL. Keep in sync
# with the pgvector column definition in Supabase.
EMBEDDING_DIM = 1024

# --- Retrieval thresholds and limits ---------------------------------------
# Number of rules kept from hybrid search (vector + keyword, merged with
# Reciprocal Rank Fusion) for each question.
TOP_K = 5

# How many candidates each search (vector and keyword) contributes before the
# two lists are merged. Larger than TOP_K so a rule that ranks moderately in
# both can still win overall.
HYBRID_CANDIDATES = 20

# Reciprocal Rank Fusion constant: each search adds 1 / (RRF_K + rank) to a
# rule's score. 60 is the standard value; it keeps one search's #1 from
# drowning out a rule that both searches rank highly.
RRF_K = 60

# Weighted fusion (Phase 6 experiment 2, sql/005_hybrid_search_v2.sql): each
# search's 1 / (RRF_K + rank) is multiplied by its weight. Postgres ts_rank
# counts matching words but doesn't weight rare words higher (unlike BM25), so
# common words like "client" outweigh rare, specific ones; a lower keyword
# weight lets the vector ranking lead. Both 1.0 = the original hybrid_search
# order. 0.25 chosen over 0.5 by the keep rule (dev MRR 0.833 -> 0.889,
# docs/decisions.md, Experiment 2). A rule named by ID is always ranked 1st.
# hybrid_search_v4 (sql/007_chunks_v2.sql) is the same search over chunks_v2.
# The older hybrid_search / _v2 / _v3 were dropped after Phase 8 (sql/008).
HYBRID_SEARCH_FUNCTION = "hybrid_search_v4"
VECTOR_WEIGHT = 1.0
KEYWORD_WEIGHT = 0.25

# Reranking (Phase 6 experiment 3): hybrid search returns its top
# RERANK_CANDIDATES fused rules, Voyage's reranker re-orders them against the
# question, and the top TOP_K of that order are used. A rule named by ID stays
# 1st and is never reranked. Reranking runs before the "not covered" gate,
# which uses the top rerank score (RERANK_GATE). If the rerank call still fails
# after its retries, the fused order and the raw cosine cut-off are used.
RERANK_MODEL = "rerank-3-lite"

# The table rules are read from (search function above, named and Related
# rules) and that rag.ingest (and auto-ingest) writes to. chunks_v2 holds each
# rule without its old "Applies when" line plus a generated retrieval context
# (Phase 6 experiment 5, blue-green switch 2026-12-07). The old `chunks` and
# `chunks_exp` tables were dropped after Phase 8 (sql/008), so there is no rollback.
CHUNKS_TABLE = "chunks_v2"

# Generated retrieval context per rule (rag/contexts.py): 1-2 sentences on the
# situations a rule covers, prepended to the embedded and keyword-indexed text
# (the answer step never sees it). Made at ingest; reused while a rule's text
# is unchanged.
CONTEXT_MODEL = "claude-haiku-5-5"
CONTEXT_EFFORT = "low"
CONTEXT_MAX_TOKENS = 1000  # thinking included; contexts are 1-2 sentences

# How many fused candidates hybrid search returns for the reranker. 40 =
# 2 x HYBRID_CANDIDATES, i.e. every fused candidate (exp/rerank-gate option b;
# was 20).
RERANK_CANDIDATES = 40

# "Not covered" gate on the reranker (exp/rerank-gate option b): if the BEST
# rerank score among all fused candidates is below this, the assistant says the
# handbook doesn't cover it, without a model call. Chosen from the dev and
# calibration sets only (results/2026-12-10_2340_rerank_scores.md): lowest
# covered question 0.566 (D08), not-covered 0.376-0.692. Questions naming a
# rule ID skip the gate; if the rerank call fails, the raw cosine cut-off
# SIMILARITY_THRESHOLD is used instead.
RERANK_GATE = 0.5

# Maximum rules passed to the model: the TOP_K matches plus the rules named in
# their "Related:" lines (duplicates removed), cut off at this many.
MAX_CONTEXT_RULES = 8

# Minimum RAW cosine similarity (not the fused RRF score) of the BEST match for the question to count as
# covered by the handbook. If even the best match is below this, the assistant
# says the handbook doesn't cover it instead of calling the model. Since
# exp/rerank-gate option (b) this is only the fallback when reranking fails;
# RERANK_GATE is the normal gate.
SIMILARITY_THRESHOLD = 0.4

# Rules the assistant points to when the handbook doesn't cover the next step.
ESCALATION_RULE_IDS = ("CO-5.2", "AP-1.4")

# --- Embedding requests ----------------------------------------------------
# Ingest packs rules into as few Voyage requests as possible. A request is
# capped by token count (measured with Voyage's own tokenizer). On the free
# tier (10K tokens per minute) the cap was 9_000, so the handbook (~13.6K
# tokens) went as 2 requests with a 60s pause. Since 2026-12-06 the account is
# on Voyage Usage Tier 1, so the cap is 100_000 and the whole handbook goes in
# 1 request; the pause only applies if it ever grows past that.
EMBED_BATCH_MAX_TEXTS = 1000
EMBED_BATCH_MAX_TOKENS = 100_000
EMBED_BATCH_PAUSE_SECONDS = 2

# When Voyage rate-limits a request during ingest, wait this long and retry, up to this many
# times, before giving up.
EMBED_RATE_LIMIT_WAIT_SECONDS = 25
EMBED_RATE_LIMIT_RETRIES = 4

# --- Timeouts and retries (live app) ----------------------------------------
# Every call to Voyage, Supabase and Claude gives up after API_TIMEOUT_SECONDS
# and is tried again up to API_RETRIES times (so at most 3 attempts), waiting
# API_RETRY_WAIT_SECONDS between attempts. If all attempts fail, the visitor
# sees UNAVAILABLE_MESSAGE (app.py) and the error is written to the log.
# The follow-up rewrite is the exception: it keeps REWRITE_TIMEOUT_SECONDS and
# no retries, because it falls back to searching without the rewrite instead.
API_TIMEOUT_SECONDS = 20
API_RETRIES = 2
API_RETRY_WAIT_SECONDS = 2

# A question embedding that hits Voyage's rate limit waits this long before each
# retry, so a busy minute can pass. (Set for the free tier's 3 requests per
# minute; on Usage Tier 1 a rate limit should be rare, and the retries stay.)
QUERY_RATE_LIMIT_WAIT_SECONDS = 20

# --- Public demo limits ----------------------------------------------------
# Questions one browser session (one open tab of the app) may ask.
SESSION_QUESTION_LIMIT = 20

# Questions all visitors together may ask, over a rolling hour and a rolling
# 24 hours. Counted in the Supabase table question_log (sql/003_usage_limits.sql).
GLOBAL_HOURLY_LIMIT = 100
GLOBAL_DAILY_LIMIT = 500

# Longer questions are rejected before anything else runs.
MAX_QUESTION_CHARS = 500

# --- Question log, feedback and the Gaps page --------------------------------
# Each answered question's row in question_log (sql/004_question_log_details.sql)
# also gets the rewritten query, retrieved rules with similarity, answer text,
# latency per stage, tokens, cost and model; visitors can add a thumbs up/down.
# The optional comment after a thumbs down is cut off at this many characters
# (the database refuses longer ones too).
FEEDBACK_COMMENT_MAX_CHARS = 300

# The Gaps page lists at most this many rows (newest first); the CSV export
# contains the same rows.
GAPS_MAX_ROWS = 500

# Seconds the Gaps page waits after a wrong password, to slow down guessing.
GAPS_WRONG_PASSWORD_DELAY_SECONDS = 2

# --- Chunking --------------------------------------------------------------
# Target size of each handbook chunk, in characters, and the overlap between
# consecutive chunks.
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

# --- Generation ------------------------------------------------------------
# Upper bound on tokens in a generated answer (thinking included). Answers in
# the dev set use 70–420 tokens, so 600 only cuts off a runaway answer. If an
# answer is cut off, the visitor is asked for a narrower question instead.
MAX_ANSWER_TOKENS = 600

# Reasoning effort for answers. Current Claude models no longer accept a
# sampling temperature (it was removed from the Messages API); effort is the
# lever that replaces it. "low" keeps answers fast, cheap and terse, which
# suits short answers grounded in a single handbook rule.
ANSWER_EFFORT = "low"

# --- Follow-up questions ---------------------------------------------------
# How many earlier question/answer turns of a chat are kept and used to turn a
# follow-up ("and what about the deposit?") into a standalone question.
HISTORY_TURNS = 3

# Model and limits for that rewrite. If the rewrite fails or takes longer than
# REWRITE_TIMEOUT_SECONDS, the previous question and the new one, joined, are
# searched instead. 2.5s: 30 rewrite calls timed alone on 2026-12-06 had p95
# 1.39s, max 1.53s (eval/measure_rewrite.py), but inside the pipeline the
# rewrite ran slower (p95 ~1.9s, one call 2.01s), so 2.0s was still too tight.
REWRITE_MODEL = "claude-haiku-5-5"
REWRITE_MAX_TOKENS = 200
REWRITE_TIMEOUT_SECONDS = 2.5

# --- Evaluation (eval/run_eval.py) ------------------------------------------
# Model that grades whether an answer contains the must_contain facts and
# avoids the must_not_contain ones. A stronger model than the one answering.
GRADER_MODEL = "claude-sonnet-5-5"
GRADER_EFFORT = "medium"
GRADER_MAX_TOKENS = 4000
# The grader is not part of the live app, so it gets more time than
# API_TIMEOUT_SECONDS: a medium-effort Sonnet reply can take longer than 20s.
GRADER_TIMEOUT_SECONDS = 120

# Prices in US dollars per million tokens, used to report cost per question
# (by the eval script, and in question_log for the live app; the live app counts
# Claude tokens and the Voyage rerank call; a question's Voyage embedding costs
# well under $0.000001 and isn't counted).
# Anthropic first-party rates; Voyage's published rates for voyage-4-lite and
# rerank-3-lite (the first 200M rerank tokens are free; this counts list price).
PRICES_PER_MTOK = {
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00},
    "claude-sonnet-5": {"input": 2.00, "output": 10.00},  # grader refusal fallback
    "voyage-4-lite": {"input": 0.02, "output": 0.0},
    "rerank-3-lite": {"input": 0.02, "output": 0.0},  # per rerank "total_tokens"
}

# Each eval question makes one embedding request. On the free tier (3 requests
# per minute) questions were spaced 21s apart; on Voyage Usage Tier 1 (since
# 2026-12-06) this is just a small safety gap (start to start). clients.embed
# still waits and retries if a rate limit is hit anyway.
EVAL_MIN_SECONDS_PER_QUESTION = 1

# Before a run starts, the eval waits until this long has passed since the last
# saved result (was 60s on the free tier, where a run started straight after
# another could stay rate-limited throughout).
EVAL_PAUSE_BETWEEN_RUNS_SECONDS = 5

# If a question fails with an error (e.g. a dropped network connection), the
# eval waits and runs it again from the start, up to this many extra times.
# A question that still errors is reported as an error, not a quality failure.
EVAL_ERROR_RETRIES = 2
EVAL_ERROR_WAIT_SECONDS = 30
