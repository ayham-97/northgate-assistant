"""Northgate Assistant (public demo): entry point with two pages.

Run with:  uv run streamlit run app.py

- Chat (views/chat.py): the staff knowledge assistant, with thumbs up / down.
- Gaps (views/gaps.py): password-protected list of not_covered questions and
  thumbs-down answers, for the handbook owner.
"""

import logging

import streamlit as st

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

st.set_page_config(page_title="Northgate Assistant", page_icon="🏢")

page = st.navigation(
    [
        st.Page("views/chat.py", title="Chat", icon="💬", default=True),
        st.Page("views/gaps.py", title="Gaps", icon="📋", url_path="gaps"),
    ]
)
page.run()
