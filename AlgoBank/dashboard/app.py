"""AlgoBank dashboard entry point.

Run with:  streamlit run app.py
File names are plain ASCII so they unzip cleanly on Windows; icons are set here.
"""
import sys
import threading

import streamlit as st

from utils.loader import REPO_ROOT, ROOT

st.set_page_config(page_title="AlgoBank", page_icon=":material/account_balance:", layout="wide", initial_sidebar_state="collapsed")



@st.cache_resource(show_spinner=False)
def _prewarm_assistant() -> bool:
    """Load the AI assistant in the background as soon as the dashboard starts, so the chat page opens fast."""
    for base in (REPO_ROOT, ROOT):
        if (base / "assistant" / "claude_assistant.py").exists():
            if str(base) not in sys.path:
                sys.path.insert(0, str(base))

            def _load():
                try:
                    from assistant.claude_assistant import warm_up
                    warm_up()
                except Exception:
                    pass            # the chat page shows a clear message if something is missing
            threading.Thread(target=_load, daemon=True).start()
            return True
    return False


_prewarm_assistant()

pages = [
    st.Page("views/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("views/about_project.py", title="About the Project", icon=":material/info:"),
    st.Page("views/customer_ranking.py", title="Who to Call", icon=":material/leaderboard:"),
    st.Page("views/business_impact.py", title="Business Impact", icon=":material/payments:"),
    st.Page("views/campaign_insights.py", title="Campaign Insights", icon=":material/insights:"),
    st.Page("views/model_results.py", title="Model Results", icon=":material/model_training:"),
    st.Page("views/explainability.py", title="Explainability & Fairness", icon=":material/psychology:"),
    st.Page("views/ai_assistant.py", title="AI Assistant", icon=":material/chat:"),
]
st.navigation(pages).run()
