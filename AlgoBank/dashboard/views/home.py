"""AlgoBank dashboard: home page. One idea per row: hero, key numbers, about us, how it works, try it, models, pages."""
import numpy as np
import streamlit as st

from utils import home_bento as bento
from utils.loader import MODELS, PRIMARY_MODEL, available_models, model_headline, model_predictions
from utils.theme import apply_theme

apply_theme()
bento.inject()

head = model_headline(PRIMARY_MODEL) if PRIMARY_MODEL in available_models() else None

st.markdown(bento.hero(), unsafe_allow_html=True)
c1, c2, _ = st.columns([1.3, 1.3, 3.4])
c1.page_link("views/customer_ranking.py", label="Explore the dashboard", icon=":material/arrow_forward:")
c2.page_link("views/about_project.py", label="About the project", icon=":material/info:")

if head:
    st.markdown(bento.stats([
        (f"{head['recall20'] * 100:.0f}", "%", "of subscribers reached by calling only the top 20% of the list", 0),
        (f"{head['lift20']:.1f}", "×", "better than calling customers at random", 1),
        (str(round(head["lift20"] * head["base"] * 100)), "", "subscribers found for every 100 calls", 0),
    ]), unsafe_allow_html=True)

st.markdown(bento.section("01 · About us", "Who we are", "A small team turning data into a clear call list.", bento.about()), unsafe_allow_html=True)
st.markdown(bento.section("02 · How it works", "From data to a call list", "Four steps, in plain words.", bento.steps()), unsafe_allow_html=True)

# ---- try it: move the slider and watch the result (uses the real test results of the main model) ----
preds = model_predictions(PRIMARY_MODEL)
if preds is not None:
    st.markdown(bento.section("03 · Try it", "How many customers will you call?",
                              "Move the slider. The numbers come from the real test results of our main model.", ""), unsafe_allow_html=True)
    budget = st.slider("Call budget (% of the customer list)", 5, 50, 20, step=5, key="home_budget")
    y = preds.sort_values("rank")["y_true"].to_numpy()
    n, tot = len(y), int(y.sum())
    k = max(int(round(n * budget / 100)), 1)
    found = float(np.cumsum(y)[k - 1] / tot)
    st.markdown(bento.simulator(budget, found, budget / 100, round(float(np.cumsum(y)[k - 1]) / k * 100), round(tot / n * 100)), unsafe_allow_html=True)

gallery = []
ROLE = {"Primary model": ("primary", "Primary"), "Baseline": ("baseline", "Baseline"), "Comparison": ("comparison", "Comparison")}
for m, cfg in MODELS.items():
    if model_headline(m):
        kind, label = ROLE.get(cfg.get("role", ""), ("comparison", cfg.get("role", "")))
        gallery.append({"name": m, "role": kind, "role_label": label})
if gallery:
    st.markdown(bento.section("04 · The models", "Two models, compared fairly", "One main model and one simple yardstick, tested the same way.", bento.models(gallery)),
                unsafe_allow_html=True)

st.markdown(bento.section("05 · The dashboard", "Explore the pages", "Click any card to open it.", bento.tiles()), unsafe_allow_html=True)
st.markdown("<div style='height:40px'></div>", unsafe_allow_html=True)
bento.effects()
