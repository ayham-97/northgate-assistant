"""Lazily-created, cached API clients, with timeouts and retries.

Clients are built on first use (not at import time) so that importing a module
never fails just because a key is missing — the error surfaces only when a
client is actually needed. Keys come from the environment via rag.config; their
values are never logged or printed here.

Every client gives up on a request after config.API_TIMEOUT_SECONDS:
- Claude: the Anthropic SDK itself retries API_RETRIES times (connection
  errors, timeouts, 429 and 5xx).
- Voyage and Supabase: wrap the call in with_retries() (embed() already does).
"""

import functools
import logging
import time
from typing import Callable, TypeVar

import anthropic
import voyageai
import voyageai.error
from supabase import Client, ClientOptions, create_client

from rag import config

log = logging.getLogger("northgate")

T = TypeVar("T")


@functools.lru_cache(maxsize=1)
def voyage() -> voyageai.Client:
    """Voyage client for embeddings (retries are done by embed())."""
    return voyageai.Client(
        api_key=config.get_secret(config.VOYAGE_KEY_ENV),
        timeout=config.API_TIMEOUT_SECONDS,
    )


@functools.lru_cache(maxsize=1)
def supabase() -> Client:
    """Supabase client using the service key (server-side only).

    Retries are done by with_retries(), so the library's own retry is off.
    """
    return create_client(
        config.get_secret(config.SUPABASE_URL_ENV),
        config.get_secret(config.SUPABASE_SERVICE_KEY_ENV),
        options=ClientOptions(
            postgrest_client_timeout=config.API_TIMEOUT_SECONDS,
            postgrest_client_retry=False,
        ),
    )


@functools.lru_cache(maxsize=1)
def anthropic_client() -> anthropic.Anthropic:
    """Anthropic client for answer generation."""
    return anthropic.Anthropic(
        api_key=config.get_secret(config.ANTHROPIC_KEY_ENV),
        timeout=config.API_TIMEOUT_SECONDS,
        max_retries=config.API_RETRIES,
    )


def with_retries(call: Callable[[], T], what: str) -> T:
    """Run call(), trying again up to API_RETRIES times if it raises.

    Used for Supabase queries, e.g.
        with_retries(lambda: supabase().table("chunks_v2").select(...).execute(), "chunks_v2")
    """
    for attempt in range(config.API_RETRIES + 1):
        try:
            return call()
        except Exception as error:
            if attempt == config.API_RETRIES:
                raise
            log.warning(
                "%s failed (%s), retrying (%d/%d)",
                what, type(error).__name__, attempt + 1, config.API_RETRIES,
            )
            time.sleep(config.API_RETRY_WAIT_SECONDS)
    raise AssertionError("unreachable")


def embed(
    texts: list[str],
    input_type: str,
    retries: int = config.API_RETRIES,
    rate_limit_wait: float = config.QUERY_RATE_LIMIT_WAIT_SECONDS,
) -> list[list[float]]:
    """Embed texts with Voyage in ONE request, retrying on errors.

    input_type is "document" for stored handbook text, "query" for questions.
    A rate-limit error waits rate_limit_wait seconds before the next attempt;
    any other error waits API_RETRY_WAIT_SECONDS. Ingest passes its own, more
    patient, retries and wait.
    """
    for attempt in range(retries + 1):
        try:
            return voyage().embed(
                texts, model=config.EMBEDDING_MODEL, input_type=input_type
            ).embeddings
        except Exception as error:
            if attempt == retries:
                raise
            rate_limited = isinstance(error, voyageai.error.RateLimitError)
            wait = rate_limit_wait if rate_limited else config.API_RETRY_WAIT_SECONDS
            log.warning(
                "Voyage %s; waiting %ss before retrying (%d/%d)",
                "rate limit hit" if rate_limited else f"error ({type(error).__name__})",
                wait, attempt + 1, retries,
            )
            time.sleep(wait)
    raise AssertionError("unreachable")


def rerank(query: str, documents: list[str], retries: int = config.API_RETRIES):
    """Rerank documents against query with Voyage, in ONE request.

    Returns Voyage's RerankingObject: .results (index, relevance_score; best
    first) and .total_tokens (billed: query tokens x documents + document
    tokens). Retries like embed(): a rate limit waits
    QUERY_RATE_LIMIT_WAIT_SECONDS, any other error API_RETRY_WAIT_SECONDS.
    """
    for attempt in range(retries + 1):
        try:
            return voyage().rerank(query, documents, model=config.RERANK_MODEL)
        except Exception as error:
            if attempt == retries:
                raise
            rate_limited = isinstance(error, voyageai.error.RateLimitError)
            wait = config.QUERY_RATE_LIMIT_WAIT_SECONDS if rate_limited else config.API_RETRY_WAIT_SECONDS
            log.warning(
                "Voyage rerank %s; waiting %ss before retrying (%d/%d)",
                "rate limit hit" if rate_limited else f"error ({type(error).__name__})",
                wait, attempt + 1, retries,
            )
            time.sleep(wait)
    raise AssertionError("unreachable")
