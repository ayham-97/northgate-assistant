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
# Number of chunks to retrieve from the vector / full-text search.
TOP_K = 6

# Minimum cosine similarity for a chunk to be considered relevant. Chunks below
# this are dropped before being passed to the model.
SIMILARITY_THRESHOLD = 0.4

# --- Chunking --------------------------------------------------------------
# Target size of each handbook chunk, in characters, and the overlap between
# consecutive chunks.
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

# --- Generation ------------------------------------------------------------
# Upper bound on tokens in a generated answer.
MAX_ANSWER_TOKENS = 1024

# Reasoning effort for answers. Current Claude models no longer accept a
# sampling temperature (it was removed from the Messages API); effort is the
# lever that replaces it. "low" keeps answers fast, cheap and terse, which
# suits short answers grounded in a single handbook rule.
ANSWER_EFFORT = "low"
