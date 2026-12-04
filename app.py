"""Minimal Streamlit chat UI for Northgate Assistant.

Run with:  uv run streamlit run app.py
"""

import streamlit as st

from rag.answer import answer_question

st.set_page_config(page_title="Northgate Assistant", page_icon="🏢")
st.title("Northgate Assistant")
st.caption("Ask about the Northgate Workspace staff handbook.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Replay the conversation so far.
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask a question about the handbook…"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Checking the handbook…"):
            result = answer_question(prompt)
        st.markdown(result["answer"])
        if result["rule_id"]:
            st.caption(f"Source: {result['rule_id']} · {result['title']}")

    st.session_state.messages.append(
        {"role": "assistant", "content": result["answer"]}
    )
