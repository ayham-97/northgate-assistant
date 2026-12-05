"""The Gaps page: the handbook owner's to-do list. Opened by app.py.

Lists questions the handbook didn't cover (behaviour "not_covered") and
answers visitors gave a thumbs down, newest first, with a CSV export.
Protected by the password in the GAPS_PASSWORD environment variable; until the
right password is entered, the page shows nothing from the log. If the
variable isn't set, the page stays locked.
"""

import hmac
import logging
import os
import time

import pandas as pd
import streamlit as st

from rag import config, question_log

st.title("Gaps")
st.caption(
    "Questions the handbook didn't cover and answers visitors marked 👎 — "
    "the handbook owner's to-do list."
)


def password_ok(entered: str) -> bool:
    expected = os.environ.get(config.GAPS_PASSWORD_ENV, "")
    # Constant-time comparison; an unset password never matches.
    return bool(expected) and hmac.compare_digest(entered.encode(), expected.encode())


state = st.session_state
if not state.get("gaps_unlocked"):
    with st.form("gaps_login"):
        entered = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Open")
    if submitted:
        if password_ok(entered):
            state.gaps_unlocked = True
            st.rerun()
        time.sleep(config.GAPS_WRONG_PASSWORD_DELAY_SECONDS)
        st.error("Wrong password.")
    st.stop()

if st.button("Lock page"):
    state.gaps_unlocked = False
    st.rerun()

try:
    rows = question_log.gaps()
except Exception:
    logging.getLogger("northgate").exception("Could not load the Gaps page")
    st.error("Couldn't load the question log right now. Please try again in a minute.")
    st.stop()

if not rows:
    st.success("Nothing to do: no uncovered questions or thumbs-down answers yet.")
    st.stop()

table = pd.DataFrame(
    {
        "Date (UTC)": pd.to_datetime([r["created_at"] for r in rows], utc=True).strftime(
            "%Y-%m-%d %H:%M"
        ),
        "Why listed": [
            " + ".join(
                reason
                for reason, hit in (
                    ("Not covered", r["behaviour"] == "not_covered"),
                    ("Thumbs down", r["feedback"] == "down"),
                )
                if hit
            )
            for r in rows
        ],
        "Question": [r["question"] for r in rows],
        "Answer": [r["answer"] or "" for r in rows],
        "Cited rules": [", ".join(r["cited_ids"] or []) for r in rows],
        "Feedback comment": [r["feedback_comment"] or "" for r in rows],
    }
)

not_covered = sum(r["behaviour"] == "not_covered" for r in rows)
thumbs_down = sum(r["feedback"] == "down" for r in rows)
left, right = st.columns(2)
left.metric("Not covered", not_covered)
right.metric("Thumbs down", thumbs_down)
if len(rows) == config.GAPS_MAX_ROWS:
    st.caption(f"Showing the newest {config.GAPS_MAX_ROWS} rows.")

st.download_button(
    "Download CSV",
    data=table.to_csv(index=False).encode("utf-8"),
    file_name="northgate_gaps.csv",
    mime="text/csv",
)
st.dataframe(table, hide_index=True, width="stretch")
