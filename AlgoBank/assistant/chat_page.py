"""
Streamlit chat UI for the AlgoBank assistant.

Run alone:            streamlit run assistant/chat_page.py      (from the AlgoBank folder)
Inside the dashboard: from assistant.chat_page import render_assistant ; render_assistant()
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # so "assistant" imports work

import streamlit as st
from assistant.claude_assistant import ask, reload_knowledge, MODEL

EXAMPLES = [
    "Which clients should we call first?",
    "Why was the duration column removed?",
    "How good is the Logistic Regression model?",
    "What is the subscription rate for students without a housing loan?",
]


def render_assistant():
    st.subheader("🤖 Ask the AlgoBank Assistant")
    st.caption(f"Powered by Claude ({MODEL}). Answers come from the project notebooks, reports and data.")

    if "chat" not in st.session_state:
        st.session_state.chat = []

    with st.sidebar:
        if st.button("Clear chat"):
            st.session_state.chat = []
        if st.button("Reload project files"):
            reload_knowledge()
            st.success("Reloaded")

    if not st.session_state.chat:
        cols = st.columns(2)
        for i, ex in enumerate(EXAMPLES):
            if cols[i % 2].button(ex, use_container_width=True):
                st.session_state.pending = ex
                st.rerun()

    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    question = st.chat_input("Ask about the data, insights or model...") or st.session_state.pop("pending", None)
    if question:
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    answer = ask(question, st.session_state.chat[-10:])   # last 5 exchanges as memory
                except Exception as e:
                    answer = f"⚠️ {e}"
            st.markdown(answer)
        st.session_state.chat += [{"role": "user", "content": question},
                                  {"role": "assistant", "content": answer}]


if __name__ == "__main__":
    st.set_page_config(page_title="AlgoBank Assistant", page_icon="🤖")
    render_assistant()
