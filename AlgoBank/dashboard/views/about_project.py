"""AlgoBank dashboard: About the Project (the idea, how it works, the models, the team)."""
import streamlit as st

from utils import home_art as art
from utils.loader import MODELS, PRIMARY_MODEL, available_models, load_clean_data, model_headline, no_data_notice
from utils.theme import apply_theme, explain, glossary, hero, kpi_row, section

apply_theme()
art.inject()
hero("About the project", "The idea behind AlgoBank, how it works, the two models and the team.", eyebrow="AlgoBank · The story")

df = load_clean_data()
head = model_headline(PRIMARY_MODEL) if PRIMARY_MODEL in available_models() else None
ROLE = {"Primary model": ("primary", "Primary"), "Baseline": ("baseline", "Baseline"), "Comparison": ("comparison", "Comparison")}
gallery = []
for m, cfg in MODELS.items():
    h = model_headline(m)
    if not h:
        continue
    kind, label = ROLE.get(cfg.get("role", ""), ("comparison", cfg.get("role", "")))
    gallery.append({"name": m, "role": kind, "role_label": label, "recall": f"{h['recall20']:.0%}",
                    "lift": f"{h['lift20']:.2f}×", "roc": f"{h['roc_auc']:.3f}"})

tab_idea, tab_how, tab_models = st.tabs(["The idea", "How it works", "The models"])

# ---- 1. the idea ---------------------------------------------------------------------------------------------
with tab_idea:
    yes_rate = float(df["subscribed"].mean()) if df is not None else 0.117
    yes_total = max(1, round(yes_rate * 100))
    if head:
        st.markdown(
            f'<p class="hm-lead">Most customers say no to a term-deposit call, only about <b>{yes_rate:.0%}</b> say yes. '
            f'If the team calls everyone, most calls are wasted. Our model puts the likely buyers first: by calling just the '
            f'<b>top 20%</b> of the list, the team reaches about <b>{head["recall20"]:.0%}</b> of all subscribers, '
            f'<b>{head["lift20"]:.1f}× better</b> than calling at random.</p>', unsafe_allow_html=True)
    else:
        st.markdown('<p class="hm-lead">Most customers say no to a term-deposit call. Our model puts the likely buyers first, '
                    'so the same number of calls finds more subscribers.</p>', unsafe_allow_html=True)
    section("The problem and our answer")
    st.markdown(
        '<div class="hm-split"><div class="hm-card"><h4>The problem</h4><p>A bank has thousands of customers and a limited number of calls to make. '
        'Phone time costs money and most customers are not interested, so calling in no particular order wastes effort and can annoy people.</p></div>'
        '<div class="hm-card"><h4>Our answer</h4><p>Learn from past campaign calls which customers tend to say yes, then <b>rank everyone</b> from most to least likely. '
        'The team starts at the top of the list and stops when the budget runs out.</p></div></div>',
        unsafe_allow_html=True)

    st.markdown(art.band("growth.jpg", "What it means in money",
                         '<p>Fewer wasted calls means the same phone budget finds <b>more subscribers</b>, or the same result needs <b>fewer calls</b>.</p>'
                         '<p>Open <b>Business Impact</b> and enter your own cost per call and value per subscriber to see the profit.</p>'),
                unsafe_allow_html=True)
    st.markdown(art.band("analytics.jpg", "The data behind it",
                         '<p>The model learns from past campaign calls: who was called, when, how many times, and who said yes. '
                         'The numbers below summarise that history.</p>', flip=True), unsafe_allow_html=True)
    if df is None:
        no_data_notice()
    else:
        kpi_row([
            {"label": "Customers contacted", "value": len(df), "fmt": "int", "sub": "May 2008 – Nov 2010"},
            {"label": "Said yes", "value": int(df["subscribed"].sum()), "fmt": "int", "sub": "subscribed to the deposit"},
            {"label": "Yes rate", "value": float(df["subscribed"].mean()), "fmt": "pct", "sub": f"about 1 in {round(1 / float(df['subscribed'].mean()))} contacts"},
            {"label": "Calls per customer", "value": float(df["campaign"].mean()), "fmt": "dec", "sub": "average in this campaign"},
        ])
    explain("<b>Recommended next step:</b> call the top 20% of customers on the ranked list. "
            "Open <b>Who to Call</b> for the list and <b>Business Impact</b> to see what it means in subscribers and money.", "✅")

# ---- 2. how it works -----------------------------------------------------------------------------------------
with tab_how:
    section("From data to a call list, in four steps")
    st.markdown(art.flow(), unsafe_allow_html=True)
    explain("<b>Use the rank, not the score.</b> A model score is a way to sort customers. What matters is who comes first on the list, "
            "not the exact percentage next to a name.", "🧭")
    section("Terms in plain English")
    glossary()
    st.caption("Historical data: patterns are ideas to test, not proof of cause.")

# ---- 3. the models -------------------------------------------------------------------------------------------
with tab_models:
    section("Two models, compared fairly")
    st.caption("Results when calling the top 20% of customers, tested on the latest records the models had never seen.")
    if gallery:
        st.markdown(art.model_gallery(gallery), unsafe_allow_html=True)
    else:
        no_data_notice()
    explain("<b>Why CatBoost is our main model:</b> it gives the team the best ranked call list overall. Logistic Regression is kept "
            "as a simple yardstick, so the result is not just one model's opinion.", "🧠")

# ---- team (shown only when names are filled in utils/home_art.py -> TEAM) --------------------------------------
team = art.team_block()
if team:
    section("Meet the team")
    st.markdown(team, unsafe_allow_html=True)
