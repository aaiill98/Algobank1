"""Ranked customer list and Lift@K / Recall@K vs random calling, from actual model test predictions."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.loader import (MODELS, budget_policy_table, PRIMARY_MODEL, load_clean_data, load_model_file, load_output, model_predictions,
                          test_size, waiting_notice)
from utils.theme import MUTED, TEAL, VIOLET, apply_theme, explain, glossary, hero, kpi_row, note, section, waiting

apply_theme()
hero("Who to call first", "Pick how many customers you can call. See how many subscribers that reaches, and download the list.",
     "Customer prioritization")

# Sources: the primary model (CatBoost) first; each model's test predictions; Abdulaziz's final ranking when it arrives.
sources = {}
for m in MODELS:
    p = model_predictions(m)
    if p is not None:
        sources[f"{m} (test set)"] = p
final = load_output("ranked_customers")
if final is not None and "y_true" in final.columns:
    sources["Final ranking (team)"] = final

# If the primary model's customer-level predictions are missing, show its budget summary table instead.
SUMMARY = f"{PRIMARY_MODEL} (budget summary)"
mlp_bt = load_model_file(PRIMARY_MODEL, "lift_recall_vs_random")
mlp_summary_mode = f"{PRIMARY_MODEL} (test set)" not in sources and mlp_bt is not None
options = ([SUMMARY] if mlp_summary_mode else []) + list(sources)

if not options:
    waiting_notice("ranked_customers", "Abdulaziz", "Nov 27")
    st.stop()

c1, c2 = st.columns([1, 2])
with c1:
    src = st.selectbox("Which model's list?", options, index=0)

if src == SUMMARY:
    # ---- Summary mode (from the notebook's budget table, no customer-level rows) ---------------
    with c2:
        budget = st.select_slider("Call budget: % of customers you will call", options=[int(b) for b in mlp_bt["call_budget_%"]], value=20)
    row = mlp_bt[mlp_bt["call_budget_%"] == budget].iloc[0]
    n = test_size() or 0
    base = float(load_model_file(PRIMARY_MODEL, "final_test_metrics").iloc[0]["actual_rate"])
    k, pos = int(n * budget / 100), n * base
    found = float(row["precision"]) * k
    kpi_row([
        {"label": "Customers to call", "value": k, "fmt": "int", "sub": f"the top {budget}% of {n:,}"},
        {"label": "Subscribers found", "value": float(row["recall"]), "fmt": "pct", "sub": f"random calling: {budget}%"},
        {"label": "Better than random", "value": float(row["lift"]), "fmt": "x", "sub": "times more subscribers"},
        {"label": "Subscribers reached", "value": found, "fmt": "int", "sub": f"random calls would reach ≈ {pos * budget / 100:,.0f}"},
    ])
    xs = [0] + [int(b) for b in mlp_bt["call_budget_%"]] + [100]
    ys = [0] + [float(v) for v in mlp_bt["recall"]] + [1]
    fig = go.Figure()
    fig.add_scatter(x=[0, 100], y=[0, 1], name="Calling at random", mode="lines", line=dict(dash="dot", color=MUTED))
    fig.add_scatter(x=xs, y=ys, name="Calling in model order", mode="lines+markers", line=dict(color=TEAL, width=4),
                    marker=dict(size=9), fill="tonexty", fillcolor="rgba(46,230,197,.12)")
    fig.add_vline(x=budget, line_dash="dash", line_color=VIOLET, annotation_text=f"budget {budget}%", annotation_font_color=VIOLET)
    fig.update_layout(title="The further down the list you call, the more subscribers you reach",
                      xaxis_title="% of customers called (most likely first)", yaxis_title="% of subscribers reached",
                      yaxis_tickformat=".0%")
    st.plotly_chart(fig, theme=None, width="stretch", key="gains_summary")
    section("Call list")
    waiting("outputs/catboost/catboost_test_predictions.csv", "Team", "one extra export cell (see EXPORT_CELL.md)")
    st.stop()

with c2:
    budget = st.slider("Call budget: % of customers you will call", 5, 50, 20, step=5)

r = sources[src].sort_values("rank").reset_index(drop=True)
y = r["y_true"].to_numpy()
total_pos = y.sum()
k = int(len(r) * budget / 100)
found = y[:k].sum()
base = total_pos / len(r)
recall_k = found / total_pos
lift_k = (found / k) / base

kpi_row([
    {"label": "Customers to call", "value": k, "fmt": "int", "sub": f"the top {budget}% of {len(r):,}"},
    {"label": "Subscribers found", "value": float(recall_k), "fmt": "pct", "sub": f"random calling: {budget}%"},
    {"label": "Better than random", "value": float(lift_k), "fmt": "x", "sub": "times more subscribers"},
    {"label": "Subscribers reached", "value": float(found), "fmt": "int",
     "sub": f"random calls would reach ≈ {total_pos * budget / 100:,.0f}"},
])
if src.endswith("(test set)"):
    st.caption(f"Checked on the latest {len(r):,} customers the model never saw · their real yes rate was {base:.1%}")

pct = np.arange(1, 101)
idx = (len(r) * pct / 100).astype(int).clip(1)
cum = np.cumsum(y)
gains = pd.DataFrame({"k_pct": pct, "model_recall": cum[idx - 1] / total_pos})

model_name = next((m for m in MODELS if src.startswith(m)), None)
bt = budget_policy_table(model_name) if model_name else None

tab_list, tab_pay, tab_pol = st.tabs(["Call list", "Payoff by budget", "Fixed cut-off vs top-k"])

# ---- Tab 1: the list the team actually uses --------------------------------------------------
with tab_list:
    explain("This is the list to work from: customers sorted from most to least likely to subscribe. Call from the top down.")
    data = load_clean_data()
    show = r.head(k).copy()
    extra = [c for c in ["age", "job", "marital", "balance", "contact", "poutcome"] if data is not None and c in data.columns]
    if extra:
        show = show.merge(data[extra], left_on="customer_id", right_index=True, how="left")
    show = show.rename(columns={"probability": "model_score"})
    view_cols = [c for c in ["rank", "customer_id", "model_score"] + extra if c in show.columns]
    pretty = {"rank": "Rank", "customer_id": "Customer ID", "model_score": "Model score", "age": "Age", "job": "Job", "marital": "Marital status",
              "balance": "Balance", "contact": "Contact channel", "poutcome": "Previous campaign"}
    st.dataframe(show[[c for c in view_cols if c != "model_score"]].rename(columns=pretty), hide_index=True, width="stretch", height=460)
    st.download_button("Download call list (CSV)", show[view_cols].to_csv(index=False), "call_list.csv", "text/csv")
    st.caption("Follow the rank order, not the score: the score is not an exact probability. Customer ID is the customer's row in the data.")

# ---- Tab 2: what the budget buys -------------------------------------------------------------
with tab_pay:
    explain("The further down the list you call, the more subscribers you reach. The shaded gap is what the model adds over calling at random.")
    fig = go.Figure()
    fig.add_scatter(x=[0, 100], y=[0, 1], name="Calling at random", mode="lines", line=dict(dash="dot", color=MUTED))
    fig.add_scatter(x=np.r_[0, gains["k_pct"]], y=np.r_[0, gains["model_recall"]], name="Calling in model order", mode="lines",
                    line=dict(color=TEAL, width=4), fill="tonexty", fillcolor="rgba(46,230,197,.12)")
    fig.add_vline(x=budget, line_dash="dash", line_color=VIOLET, annotation_text=f"budget {budget}%",
                  annotation_font_color=VIOLET)
    fig.update_layout(title="Share of subscribers reached vs share of customers called",
                      xaxis_title="% of customers called (most likely first)",
                      yaxis_title="% of subscribers reached", yaxis_tickformat=".0%")
    st.plotly_chart(fig, theme=None, width="stretch", key="gains")
    if bt is not None:
        section("What each call budget delivers")
        tbl = pd.DataFrame({
            "Call budget": bt["call_budget_%"].astype(str) + "%",
            "Subscribers found": (bt["B_recall"] * 100).round(1).astype(str) + "%",
            "Better than random": bt["B_lift"].round(2).astype(str) + "×",
            "Subscribers per 100 calls": bt["B_subscribers_per_100_calls"].round(0).astype(int),
        })
        st.dataframe(tbl, hide_index=True, width="stretch")

# ---- Tab 3: why we call exactly the top k% ---------------------------------------------------
with tab_pol:
    explain("Two ways to decide who to call. A <b>score cut-off</b> (call everyone above a score) drifts from period to period. "
            "<b>Top-k</b> calls exactly the budget you chose, so cost stays predictable.", "⚖️")
    if bt is not None:
        tbl = pd.DataFrame({
            "Call budget": bt["call_budget_%"].astype(str) + "%",
            "Score cut-off (from validation)": bt["threshold_from_validation"].round(4),
            "Cut-off: share called": bt["A_called_%"].round(1).astype(str) + "%",
            "Top-k: share called": bt["B_called_%"].round(1).astype(str) + "%",
            "Top-k: subscribers found": (bt["B_recall"] * 100).round(1).astype(str) + "%",
            "Top-k: better than random": bt["B_lift"].round(2).astype(str) + "×",
            "Top-k: subscribers per 100 calls": bt["B_subscribers_per_100_calls"].round(1),
        })
        if bt["A_recall"].notna().all():
            tbl.insert(3, "Cut-off: subscribers found", (bt["A_recall"] * 100).round(1).astype(str) + "%")
        st.dataframe(tbl, hide_index=True, width="stretch")
        a20 = bt.loc[bt["call_budget_%"] == 20, "A_called_%"]
        note("<b>Policy: call exactly the top k% of the list.</b>"
             + (f" A cut-off would have called {a20.iloc[0]:.0f}% of customers at the 20% budget." if not a20.empty else ""))
    else:
        st.caption("No budget table available yet.")
glossary()
