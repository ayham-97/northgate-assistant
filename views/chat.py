"""The chat page of Northgate Assistant (public demo). Opened by app.py.

Before any model call, each question goes through the demo limits in
rag/limits.py: length, this browser session's count, then the shared hourly and
daily count in Supabase. Any failure after the retries shows one friendly
message; the details go to the server log only.

After answering, the question's question_log row gets the answer details
(rag/question_log.py). Each answer has thumbs up / down buttons; after a thumbs
down the visitor can add an optional comment. Both go to the same row.
"""

import logging
import uuid

import streamlit as st

from rag import config, limits, question_log
from rag.answer import AnswerTooLong, answer_question

log = logging.getLogger("northgate")

UNAVAILABLE_MESSAGE = "The assistant is unavailable right now, please try again in a minute."
TOO_LONG_ANSWER_MESSAGE = (
    "That answer turned out too long for this demo. Please try a narrower question, "
    "for example about one step or one fee."
)
VISITOR_NOTICE = (
    "Demo with a fictional company. Questions are logged to improve the handbook. "
    "Don't enter personal information."
)
EXAMPLE_QUESTIONS = [
    "What time does the center open?",
    "Client signed the lease but hasn't paid yet. Can I send it for countersigning?",
    "Client is asking us to waive the late fee. Can I?",
]

st.title("Northgate Assistant")
st.info(VISITOR_NOTICE, icon="ℹ️")
st.caption("Ask about the Northgate Workspace staff handbook.")

# How each behaviour is labelled under an answer.
BEHAVIOUR_LABELS = {
    "answer": "✅ Answer: you can handle this",
    "route": "↪️ Route: someone else must decide or approve",
    "not_covered": "❔ Not covered by the handbook",
}


def show_details(msg: dict) -> None:
    """Behaviour, cited rules and (if rewritten) the question that was searched."""
    if not msg.get("behaviour"):
        return  # a limit or error notice, not an answer
    lines = [BEHAVIOUR_LABELS.get(msg["behaviour"], msg["behaviour"])]
    if msg["cited_ids"]:
        lines.append("Rules cited: " + ", ".join(msg["cited_ids"]))
    if msg.get("search_query") and msg["search_query"] != msg.get("question"):
        lines.append(f"Searched as: “{msg['search_query']}”")
    st.caption("  \n".join(lines))


def _feedback_changed(msg: dict, key: str) -> None:
    """Save a thumbs click (st.feedback: 0 = down, 1 = up, None = taken back)."""
    msg["feedback"] = {0: "down", 1: "up"}.get(st.session_state[key])
    question_log.save_feedback(msg["log_id"], msg["feedback"])


def show_feedback(msg: dict) -> None:
    """Thumbs up / down under an answer; after a thumbs down, an optional comment."""
    log_id = msg.get("log_id")
    if not msg.get("behaviour") or log_id is None:
        return  # a limit or error notice: nothing to rate
    key = f"feedback_{log_id}"
    st.feedback("thumbs", key=key, on_change=_feedback_changed, args=(msg, key))

    if msg.get("feedback") == "up":
        st.caption("Thanks for the feedback!")
    elif msg.get("feedback") == "down":
        if msg.get("comment_sent"):
            st.caption("Thanks — your comment was saved.")
            return
        with st.form(f"comment_{log_id}"):
            comment = st.text_area(
                "What was wrong? Optional",
                max_chars=config.FEEDBACK_COMMENT_MAX_CHARS,
                height=80,
            )
            if st.form_submit_button("Submit") and comment.strip():
                if question_log.save_comment(log_id, comment):
                    msg["comment_sent"] = True
                    st.rerun()
                st.error("Sorry, the comment couldn't be saved. Please try again.")


def answer_or_refuse(prompt: str, history: list[dict]) -> dict:
    """Check the limits, then answer. Returns the assistant message to show.

    Nothing that costs a model call happens until every limit has passed.
    """
    notice = {"role": "assistant", "question": prompt, "behaviour": None, "cited_ids": []}

    if message := limits.too_long_message(prompt):
        return {**notice, "content": message}
    if message := limits.session_limit_message(st.session_state.questions_asked):
        return {**notice, "content": message}

    try:
        reservation = limits.reserve(st.session_state.session_id, prompt)
    except Exception:
        log.exception("Usage-limit check failed")
        return {**notice, "content": UNAVAILABLE_MESSAGE}
    if not reservation.allowed:
        return {**notice, "content": reservation.message}

    st.session_state.questions_asked += 1
    try:
        result = answer_question(prompt, history)
    except AnswerTooLong:
        log.warning("Answer hit MAX_ANSWER_TOKENS (question log id %s)", reservation.log_id)
        question_log.record_failure(reservation.log_id, "too_long")
        return {**notice, "content": TOO_LONG_ANSWER_MESSAGE}
    except Exception:
        log.exception("Answering failed (question log id %s)", reservation.log_id)
        question_log.record_failure(reservation.log_id, "error")
        return {**notice, "content": UNAVAILABLE_MESSAGE}

    question_log.record_answer(reservation.log_id, prompt, result)
    return {
        "role": "assistant",
        "content": result.answer,
        "question": prompt,
        "behaviour": result.behaviour,
        "cited_ids": result.cited_ids,
        "search_query": result.search_query,
        "log_id": reservation.log_id,
    }


state = st.session_state
if "messages" not in state:
    state.messages = []
if "session_id" not in state:
    state.session_id = uuid.uuid4().hex
if "questions_asked" not in state:
    state.questions_asked = 0

# Replay the conversation so far.
for msg in state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant":
            show_details(msg)
            show_feedback(msg)

# On an empty chat, offer example questions to click.
clicked = None
if not state.messages:
    st.markdown("**Try an example question:**")
    for example in EXAMPLE_QUESTIONS:
        if st.button(example, width="stretch"):
            clicked = example

typed = st.chat_input(f"Ask a question about the handbook (max {config.MAX_QUESTION_CHARS} characters)…")
if prompt := (typed or clicked):
    # Earlier question/answer pairs of this chat, oldest first, for follow-ups.
    # Limit and error notices are not real answers, so they are left out.
    msgs = state.messages
    history = [
        {"question": msgs[i]["content"], "answer": msgs[i + 1]["content"]}
        for i in range(0, len(msgs) - 1, 2)
        if msgs[i]["role"] == "user"
        and msgs[i + 1]["role"] == "assistant"
        and msgs[i + 1].get("behaviour")
    ][-config.HISTORY_TURNS :]

    state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Checking the handbook…"):
            reply = answer_or_refuse(prompt, history)
        st.markdown(reply["content"])
        show_details(reply)
        show_feedback(reply)

    state.messages.append(reply)
    if clicked:
        st.rerun()  # redraw without the example buttons
