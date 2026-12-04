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
