"""Minimal Streamlit chat UI for Northgate Assistant.

Run with:  uv run streamlit run app.py
"""

import streamlit as st

from rag import config
from rag.answer import answer_question

st.set_page_config(page_title="Northgate Assistant", page_icon="🏢")
st.title("Northgate Assistant")
st.caption("Ask about the Northgate Workspace staff handbook.")

# How each behaviour is labelled under an answer.
BEHAVIOUR_LABELS = {
    "answer": "✅ Answer: you can handle this",
    "route": "↪️ Route: someone else must decide or approve",
    "not_covered": "❔ Not covered by the handbook",
}


def show_details(msg: dict) -> None:
    """Behaviour, cited rules and (if rewritten) the question that was searched."""
    lines = [BEHAVIOUR_LABELS.get(msg["behaviour"], msg["behaviour"])]
    if msg["cited_ids"]:
        lines.append("Rules cited: " + ", ".join(msg["cited_ids"]))
    if msg.get("search_query") and msg["search_query"] != msg.get("question"):
        lines.append(f"Searched as: “{msg['search_query']}”")
    st.caption("  \n".join(lines))


if "messages" not in st.session_state:
    st.session_state.messages = []

# Replay the conversation so far.
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant":
            show_details(msg)

if prompt := st.chat_input("Ask a question about the handbook…"):
    # Earlier question/answer pairs of this chat, oldest first, for follow-ups.
    msgs = st.session_state.messages
    history = [
        {"question": msgs[i]["content"], "answer": msgs[i + 1]["content"]}
        for i in range(0, len(msgs) - 1, 2)
        if msgs[i]["role"] == "user" and msgs[i + 1]["role"] == "assistant"
    ][-config.HISTORY_TURNS :]

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Checking the handbook…"):
            result = answer_question(prompt, history)
        reply = {
            "role": "assistant",
            "content": result.answer,
            "question": prompt,
            "behaviour": result.behaviour,
            "cited_ids": result.cited_ids,
            "search_query": result.search_query,
        }
        st.markdown(result.answer)
        show_details(reply)

    st.session_state.messages.append(reply)
