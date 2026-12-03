"""AI Assistant page: chat UI around Batool's assistant module (assistant/claude_assistant.py).

The module lives in the repo's `assistant/` folder (next to `dashboard/`). It answers from the project
notebooks, docs and result tables, and calls a safe statistics tool on bank_clean.csv for exact numbers.
"""
import sys
import threading

import streamlit as st

from utils.loader import REPO_ROOT, ROOT
from utils.theme import apply_theme, hero, note, waiting

apply_theme()
hero("Ask AlgoBank", "Ask in Arabic or English. Answers come from the project's results and exact statistics.", "Generative AI assistant")

# Find the assistant package: repo root first (where Batool keeps it), then inside dashboard/
for base in (REPO_ROOT, ROOT, ROOT.parent):
    if (base / "assistant" / "claude_assistant.py").exists():
        if str(base) not in sys.path:
            sys.path.insert(0, str(base))
        break
else:
    note("The assistant is not available in this copy of the dashboard yet.")
    st.stop()

try:
    from assistant.claude_assistant import MODEL, ask_stream, is_ready, reload_knowledge, warm_cache, warm_up
except ModuleNotFoundError as e:
    st.error(f"The assistant needs the `{e.name}` package. In the terminal run:  "
             "`python -m pip install -r requirements.txt`  then restart the dashboard.")
    st.stop()

EXAMPLES = [
    "Which clients should we call first?",
    "Why was the duration column removed?",
    "How good is the CatBoost (primary) model?",
    "What is the subscription rate for students without a housing loan?",
]

if "chat" not in st.session_state:
    st.session_state.chat = []


@st.cache_resource(show_spinner=False)
def _warm_up_once():
    """Read the notebooks/reports in a background thread, once per server run."""
    threading.Thread(target=warm_up, daemon=True).start()
    return True


_warm_up_once()
threading.Thread(target=warm_cache, daemon=True).start()     # keep the prompt cache hot while this page is open

top_l, top_r = st.columns([3, 1])
with top_l:
    st.caption(f"Powered by Claude ({MODEL}) · " + ("ready" if is_ready() else "warming up, the first answer may take a few seconds"))
with top_r:
    b1, b2 = st.columns(2)
    if b1.button("Clear chat", width="stretch"):
        st.session_state.chat = []
        st.rerun()
    if b2.button("Reload files", width="stretch", help="Use after notebooks or reports change"):
        reload_knowledge()
        st.toast("Project files reloaded")

if not st.session_state.chat:
    cols = st.columns(2)
    for i, ex in enumerate(EXAMPLES):
        if cols[i % 2].button(ex, width="stretch", key=f"ex_{i}"):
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
        try:
            answer = st.write_stream(ask_stream(question, st.session_state.chat[-10:]))   # text appears as it is written
        except Exception as e:  # missing API key, no internet, API error: keep the page alive
            answer = f"⚠️ {e}"
            st.markdown(answer)
    st.session_state.chat += [{"role": "user", "content": question}, {"role": "assistant", "content": answer}]

st.caption("Correlations, not proof of cause. Check key numbers against the other pages.")
