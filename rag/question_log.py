"""Writing to and reading from the question_log table (live app only).

A row is created by limits.reserve() when a question passes the usage limits
(sql/003_usage_limits.sql). After answering, record_answer() fills in the
details (sql/004_question_log_details.sql); the visitor's thumbs up / down and
optional comment are saved with save_feedback() / save_comment(). The Gaps
page reads not_covered and thumbs-down rows with gaps().

The eval script calls answer_question() directly and never imports this
module, so eval runs don't write here. No IP addresses or names are stored.

Writes never raise: the visitor already has their answer, so a failure is only
written to the server log. gaps() does raise, and the Gaps page shows an error.
"""

import datetime as dt

from rag import clients, config
from rag.answer import AnswerResult


def _update(log_id: int | None, values: dict, what: str) -> bool:
    """Update one question_log row. Returns False (and logs) on failure."""
    if log_id is None:
        return False
    try:
        clients.with_retries(
            lambda: clients.supabase()
            .table("question_log")
            .update(values)
            .eq("id", log_id)
            .execute(),
            f"question_log {what}",
        )
        return True
    except Exception:
        clients.log.exception("Could not save %s for question %s", what, log_id)
        return False


def record_answer(log_id: int | None, question: str, result: AnswerResult) -> None:
    """Fill in how a logged question was answered."""
    _update(
        log_id,
        {
            "behaviour": result.behaviour,
            "cited_ids": result.cited_ids,
            "answer": result.answer,
            "rewritten_query": result.search_query if result.search_query != question else None,
            "retrieved": result.retrieved,
            "rewrite_ms": result.rewrite_ms,
            "search_ms": result.search_ms,
            "answer_ms": result.answer_ms,
            "input_tokens": result.input_tokens,
            "output_tokens": result.output_tokens,
            "cost_usd": round(result.cost_usd, 6),
            "model": result.model,
        },
        "answer",
    )


def record_failure(log_id: int | None, outcome: str) -> None:
    """Mark a logged question as "error" or "too_long" (no answer shown)."""
    _update(log_id, {"behaviour": outcome, "cited_ids": []}, "outcome")


def save_feedback(log_id: int | None, feedback: str | None) -> bool:
    """Save "up", "down", or None (the visitor took their thumb back)."""
    return _update(
        log_id,
        {
            "feedback": feedback,
            "feedback_at": dt.datetime.now(dt.timezone.utc).isoformat() if feedback else None,
        },
        "feedback",
    )


def save_comment(log_id: int | None, comment: str) -> bool:
    """Save the optional comment after a thumbs down (cut to the max length)."""
    comment = comment.strip()[: config.FEEDBACK_COMMENT_MAX_CHARS]
    return _update(log_id, {"feedback_comment": comment or None}, "feedback comment")


def gaps() -> list[dict]:
    """not_covered questions and thumbs-down answers, newest first."""
    return (
        clients.with_retries(
            lambda: clients.supabase()
            .table("question_log")
            .select("id, created_at, question, answer, behaviour, cited_ids, feedback, feedback_comment")
            .or_("behaviour.eq.not_covered,feedback.eq.down")
            .order("created_at", desc=True)
            .limit(config.GAPS_MAX_ROWS)
            .execute(),
            "gaps",
        ).data
        or []
    )
