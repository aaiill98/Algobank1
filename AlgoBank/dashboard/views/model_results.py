"""Model results. CatBoost is the primary model; Logistic Regression is the baseline it is compared with.

Everything is read from the files the modelling notebooks save (see utils/loader.MODELS).
"""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.loader import (BASELINE_MODEL, MODELS, OUTPUTS_DIR, PRIMARY_MODEL, available_models, load_model_file,
                          load_feature_engineering, load_selection_summary, model_headline, model_predictions, test_size)
from utils.theme import AMBER, MUTED, SKY, TEAL, VIOLET, apply_theme, hero, kpi_row, note, section, waiting, explain, glossary

apply_theme()
hero("How good are the models?",
     "Each model learned from earlier customers and was tested on the latest ones it had never seen.",
     "Model results · CatBoost is primary")

models = available_models()
if not models:
    for name, m in MODELS.items():
        waiting(f"outputs/{m['folder']}/", m["owner"], m["due"])
    st.stop()

MODEL_COLORS = {PRIMARY_MODEL: TEAL, BASELINE_MODEL: VIOLET}
PRIMARY_OK = PRIMARY_MODEL in models
PRIMARY_FOLDER = MODELS[PRIMARY_MODEL]["folder"]

[_t0, _t1, _t2] = st.tabs(['Summary', 'Compare models', 'CatBoost details'])

with _t0:
    explain("<b>The short version:</b> calling the top 20% of CatBoost's list finds far more subscribers than calling at random. "
            "The other tabs go deeper. You can skip them if you only need the result.")
    # ---- Primary model ------------------------------------------------------------------------------
    section("Primary model: CatBoost")

    heads = {m: model_headline(m) for m in models}
    heads = {m: h for m, h in heads.items() if h}
    if PRIMARY_MODEL in heads:
        h = heads[PRIMARY_MODEL]
        kpi_row([
            {"label": "Ranking score (ROC-AUC)", "value": h["roc_auc"], "fmt": "dec3", "sub": "0.5 = no better than random"},
            {"label": "PR-AUC", "value": h["pr_auc"], "fmt": "dec3", "sub": f"no-model baseline = {h['base']:.3f}"},
            {"label": "Subscribers found", "value": h["recall20"], "fmt": "pct", "sub": "random calling finds 20%"},
            {"label": "Better than random", "value": h["lift20"], "fmt": "x", "sub": "times more subscribers"},
        ])
        n = f" · {h['n']:,} customers" if h["n"] else ""
        st.caption(f"Tested on the latest records{n}")
        glossary()
    else:
        waiting(f"outputs/{PRIMARY_FOLDER}/catboost_final_test_metrics.csv", MODELS[PRIMARY_MODEL]["owner"], MODELS[PRIMARY_MODEL]["due"])


with _t1:
    explain("Every model is tested on <b>exactly the same customers</b> and the same call budget, so the comparison is fair. Higher bars are better. Differences between models are small.")
    # ---- CatBoost vs baseline -----------------------------------------------------------------------------
    if PRIMARY_MODEL in heads and BASELINE_MODEL in heads:
        section("CatBoost vs the baseline, same test set and same call budget")
        comp = pd.DataFrame([{"model": m, "ROC-AUC": heads[m]["roc_auc"], "PR-AUC": heads[m]["pr_auc"],
                              "Subscribers found (top 20%)": heads[m]["recall20"]} for m in (PRIMARY_MODEL, BASELINE_MODEL)])
        long = comp.melt(id_vars="model", var_name="metric", value_name="value")
        fig = px.bar(long, x="metric", y="value", color="model", barmode="group", text_auto=".3f",
                     color_discrete_map=MODEL_COLORS, title="Time-ordered test: last 20% of records")
        fig.update_layout(yaxis_range=[0, 1.05], yaxis_title=None, xaxis_title=None, legend_title=None)
        st.plotly_chart(fig, theme=None, width="stretch", key="model_compare")
        a, b = heads[PRIMARY_MODEL], heads[BASELINE_MODEL]
        tab = pd.DataFrame({
            "Model": [PRIMARY_MODEL, BASELINE_MODEL],
            "Better than random (top 20%)": [f"{x['lift20']:.2f}×" for x in (a, b)],
            "Subscribers found (top 20%)": [f"{x['recall20']:.1%}" for x in (a, b)],
            "Subscribers per 100 calls": [f"{x['lift20'] * x['base'] * 100:.1f}" for x in (a, b)],
        })
        st.dataframe(tab, hide_index=True, width="stretch")
        ahead = a["roc_auc"] > b["roc_auc"] and a["lift20"] > b["lift20"]
        note(("CatBoost is ahead of the baseline" if ahead else "The two models are close")
             + ", but the gap is small next to the period-to-period swings.")

    note("Probabilities are approximate: use the <b>rank</b>, not the score.")

with _t2:
    explain("A closer look at CatBoost: what each call budget delivers.")
    # ---- Call budget table (CatBoost) ------------------------------------------------------------------------
    bt = load_model_file(PRIMARY_MODEL, "lift_recall_vs_random") if PRIMARY_OK else None
    if bt is not None:
        section("CatBoost: what each call budget delivers (test set)")
        xs = bt["call_budget_%"].astype(str) + "%"
        fig = go.Figure()
        fig.add_bar(x=xs, y=bt["random_recall"], name="Random calling", marker_color=MUTED)
        fig.add_bar(x=xs, y=bt["recall"], name="CatBoost ranking", marker_color=TEAL,
                    text=bt["recall"].map("{:.1%}".format), textposition="outside")
        fig.update_layout(barmode="group", title="Share of all subscribers reached at each call budget",
                          yaxis_tickformat=".0%", yaxis_range=[0, 0.8], xaxis_title="Call budget (% of customers called)",
                          yaxis_title=None, legend_title=None)
        st.plotly_chart(fig, theme=None, width="stretch", key="primary_budget")
        tbl = pd.DataFrame({
            "Budget": xs,
            "Precision": (bt["precision"] * 100).round(1).astype(str) + "%",
            "Recall": (bt["recall"] * 100).round(1).astype(str) + "%",
            "Extra recall vs random": "+" + bt["extra_recall_pts"].round(1).astype(str) + " pts",
            "Lift": bt["lift"].round(2).astype(str) + "×",
            "Subscribers per 100 calls": bt["subscribers_per_100_calls"].round(1),
        })
        st.dataframe(tbl, hide_index=True, width="stretch")
        note("<b>Policy: call exactly the top k% by rank.</b> A fixed score cut-off drifts from period to period, so the budget stays predictable only with top-k.")


st.caption("Based on past campaigns. The 20% call budget is a proposal.")
