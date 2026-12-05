"""Usage limits for the public demo, checked BEFORE any model call.

Order in the app: question length -> this browser session's count -> the
shared hourly/daily count in Supabase (reserve_question, see
sql/003_usage_limits.sql). Only if all three pass is the question answered.
The eval script calls answer_question() directly and skips all of this.
"""

from dataclasses import dataclass

from rag import clients, config


@dataclass
class Reservation:
    """Result of asking Supabase for room for one more question."""

    allowed: bool
    message: str = ""  # shown to the visitor when not allowed
    log_id: int | None = None  # question_log row, to fill in the outcome later


def _wait_text(seconds: int) -> str:
    """Turn a wait in seconds into "about 12 minutes" / "about 3 hours"."""
    minutes = max(1, -(-seconds // 60))  # round up
    if minutes < 60:
        return f"about {minutes} minute{'s' if minutes != 1 else ''}"
    hours = -(-minutes // 60)
    return f"about {hours} hour{'s' if hours != 1 else ''}"


def too_long_message(question: str) -> str | None:
    """A short message if the question is over MAX_QUESTION_CHARS, else None."""
    if len(question) <= config.MAX_QUESTION_CHARS:
        return None
    return (
        f"That question is a bit long ({len(question)} characters). Please keep it "
        f"under {config.MAX_QUESTION_CHARS} characters and ask one thing at a time."
    )


def session_limit_message(questions_asked: int) -> str | None:
    """A message if this browser session has used up its questions, else None."""
    if questions_asked < config.SESSION_QUESTION_LIMIT:
        return None
    return (
        f"You've reached this demo's limit of {config.SESSION_QUESTION_LIMIT} "
        "questions per visit — thanks for trying it! Please come back for a new "
        "visit later."
    )


def reserve(session_id: str, question: str) -> Reservation:
    """Record the question if the shared hourly and daily limits allow it.

    Raises if Supabase can't be reached after the retries; the app then shows
    the "unavailable" message.
    """
    rows = clients.with_retries(
        lambda: clients.supabase()
        .rpc(
            "reserve_question",
            {
                "p_session_id": session_id,
                "p_question": question,
                "p_hourly_limit": config.GLOBAL_HOURLY_LIMIT,
                "p_daily_limit": config.GLOBAL_DAILY_LIMIT,
            },
        )
        .execute()
        .data,
        "reserve_question",
    )
    row = rows[0]
    if row["allowed"]:
        return Reservation(allowed=True, log_id=row["log_id"])

    wait = _wait_text(row["retry_after_seconds"])
    if row["limit_hit"] == "day":
        limit = f"{config.GLOBAL_DAILY_LIMIT} questions a day"
    else:
        limit = f"{config.GLOBAL_HOURLY_LIMIT} questions an hour"
    return Reservation(
        allowed=False,
        message=(
            f"The demo is very popular right now and has reached its limit of "
            f"{limit} across all visitors. Please try again in {wait}."
        ),
    )


def record_outcome(log_id: int | None, behaviour: str, cited_ids: list[str]) -> None:
    """Fill in how a logged question was answered. Never raises: the visitor
    already has their answer, so a failure here is only logged."""
    if log_id is None:
        return
    try:
        clients.with_retries(
            lambda: clients.supabase()
            .table("question_log")
            .update({"behaviour": behaviour, "cited_ids": cited_ids})
            .eq("id", log_id)
            .execute(),
            "question_log update",
        )
    except Exception:
        clients.log.exception("Could not record the outcome of question %s", log_id)
