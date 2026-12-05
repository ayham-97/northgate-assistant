"""Lazily-created, cached API clients.

Clients are built on first use (not at import time) so that importing a module
never fails just because a key is missing — the error surfaces only when a
client is actually needed. Keys come from the environment via rag.config; their
values are never logged or printed here.
"""

import functools

import anthropic
import voyageai
from supabase import Client, create_client

from rag import config


@functools.lru_cache(maxsize=1)
def voyage() -> voyageai.Client:
    """Voyage client for embeddings."""
    return voyageai.Client(api_key=config.get_secret(config.VOYAGE_KEY_ENV))


@functools.lru_cache(maxsize=1)
def supabase() -> Client:
    """Supabase client using the service key (server-side only)."""
    return create_client(
        config.get_secret(config.SUPABASE_URL_ENV),
        config.get_secret(config.SUPABASE_SERVICE_KEY_ENV),
    )


@functools.lru_cache(maxsize=1)
def anthropic_client() -> anthropic.Anthropic:
    """Anthropic client for answer generation."""
    return anthropic.Anthropic(api_key=config.get_secret(config.ANTHROPIC_KEY_ENV))


def embed(texts: list[str], input_type: str) -> list[list[float]]:
    """Embed texts with Voyage in ONE request, waiting and retrying if rate-limited.

    input_type is "document" for stored handbook text, "query" for questions.
    """
    import time

    import voyageai.error

    for attempt in range(config.EMBED_RATE_LIMIT_RETRIES + 1):
        try:
            return voyage().embed(
                texts, model=config.EMBEDDING_MODEL, input_type=input_type
            ).embeddings
        except voyageai.error.RateLimitError:
            if attempt == config.EMBED_RATE_LIMIT_RETRIES:
                raise
            wait = config.EMBED_RATE_LIMIT_WAIT_SECONDS
            print(f"Voyage rate limit hit; waiting {wait}s before retrying…")
            time.sleep(wait)
    raise AssertionError("unreachable")
