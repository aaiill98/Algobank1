"""What drives predictions, and does the ranking work equally well across age and job groups."""
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

import plotly.graph_objects as go

from utils.loader import (MODELS, OUTPUTS_DIR, PRIMARY_MODEL, add_age_group, load_clean_data, load_model_file, load_output, load_prioritization,
                          model_coefficients, model_predictions, waiting_notice)
from utils.theme import CORAL, MUTED, SKY, TEAL, apply_theme, hero, note, section, explain, friendly, glossary

apply_theme()
hero("Why the model ranks this way", "What the model looks at, and whether it works equally well for every group of customers.", "Explainability & fairness")

[_t0, _t2] = st.tabs(['CatBoost drivers', 'Fairness by group'])

with _t0:
    explain("Each bar shows <b>how much the ranking gets worse if that factor is scrambled</b>. A longer bar means the model relies on it more. "
            "Red bars add no reliable signal.")
    # ---- Primary model: permutation importance (CatBoost) ------------------------------------------------
    section("What CatBoost relies on most")
    pi = load_model_file(PRIMARY_MODEL, "permutation_importance")
    if pi is not None:
        top_n_pi = st.slider("Factors shown", 5, len(pi), min(10, len(pi)), key="pi_n")
        d = pi.sort_values("roc_auc_drop_mean", ascending=False).head(top_n_pi).iloc[::-1]
        colors = [TEAL if v > 0 else CORAL for v in d["roc_auc_drop_mean"]]
        fig = go.Figure(go.Bar(x=d["roc_auc_drop_mean"], y=d["feature"].map(friendly), orientation="h", marker_color=colors,
                               error_x=dict(type="data", array=d["roc_auc_drop_std"], color=MUTED),
                               hovertemplate="%{y}: %{x:.4f}<extra></extra>"))
        fig.add_vline(x=0, line_color=MUTED)
        fig.update_layout(title="Importance of each factor (longer bar = more important)",
                          xaxis_title="How much the ranking gets worse without it", yaxis_title=None,
                          height=26 * len(d) + 150)
        st.plotly_chart(fig, theme=None, width="stretch", key="primary_perm")
        top3 = ", ".join(friendly(f) for f in pi.sort_values("roc_auc_drop_mean", ascending=False)["feature"].head(3))
        note(f"Top factors: <b>{top3}</b>. Red bars add no reliable signal. "
             "<i>Month</i> is the campaign calendar, not a customer trait.")


with _t2:
    explain("Is the ranking <b>equally good for every group</b> (job, age)? Large gaps would mean some groups are served worse.", "⚖️")
    # ---- Ranking performance by group ---------------------------------------------------------------
    section("Ranking performance by customer group")
    grp = load_output("group_ranking")
    pred_models = [mm for mm in MODELS if model_predictions(mm) is not None]  # primary model first
    data = load_clean_data()

    if grp is not None:
        gtype = st.radio("Group by", sorted(grp["group_type"].unique()), horizontal=True, key="grp_final")
        g = grp[grp["group_type"] == gtype]
        fig = px.bar(g, x="group", y="recall_at_k", hover_data=["n_customers"], text_auto=".2f",
                     color_discrete_sequence=[SKY], title=f"Recall at budget by {gtype}")
        st.plotly_chart(fig, theme=None, width="stretch", key="grp_final_chart")
    elif (pred_models and data is not None) or load_prioritization("job_analysis") is not None:
        mm = pred_models[0] if pred_models else PRIMARY_MODEL
        gcol = st.radio("Group by", ["age_group", "job"], horizontal=True,
                        format_func=lambda c: "Age group" if c == "age_group" else "Job")
        tbl_file = load_prioritization("age_analysis" if gcol == "age_group" else "job_analysis")
        if tbl_file is not None:      # the workstream's tables (they match the live computation exactly)
            g = pd.DataFrame({gcol: tbl_file.iloc[:, 0].astype(str), "customers": tbl_file["Total_Customers"],
                              "subscribers": tbl_file["Actual_Subscribers"], "called": tbl_file["Selected_Customers"],
                              "reached": tbl_file["Captured_Subscribers"]})
            overall = g["reached"].sum() / g["subscribers"].sum()
            mm = PRIMARY_MODEL
        else:
            p = model_predictions(mm).sort_values("rank").reset_index(drop=True)
            k = int(len(p) * 0.20)
            p["called"] = np.arange(len(p)) < k
            d = add_age_group(data)
            p = p.merge(d[["age_group", "job"]], left_on="customer_id", right_index=True, how="left")
            p["hit"] = p["y_true"].astype(bool) & p["called"]
            g = p.groupby(gcol, observed=True).agg(customers=("y_true", "size"), subscribers=("y_true", "sum"),
                                                   called=("called", "sum"), reached=("hit", "sum"))
            g = g.reset_index()
            g[gcol] = g[gcol].astype(str)
            overall = p.loc[p["called"], "y_true"].sum() / p["y_true"].sum()
        g["recall_at_20"] = g["reached"] / g["subscribers"].replace(0, np.nan)
        g["share_called"] = g["called"] / g["customers"]
        g["sub_rate"] = g["subscribers"] / g["customers"]
        g = g[g["subscribers"] >= 10]
        long = g.melt(id_vars=[gcol, "customers"], value_vars=["recall_at_20", "sub_rate"], var_name="measure", value_name="value")
        long["measure"] = long["measure"].map({"recall_at_20": "Share of the group's subscribers reached (top 20%)",
                                               "sub_rate": "Subscription rate in the group"})
        order = list(g.sort_values("recall_at_20")[gcol])
        fig = px.bar(long, x="value", y=gcol, color="measure", orientation="h", barmode="group",
                     text=long["value"].map("{:.0%}".format), hover_data={"customers": ":,"},
                     category_orders={gcol: order},
                     color_discrete_map={"Share of the group's subscribers reached (top 20%)": SKY,
                                         "Subscription rate in the group": MUTED},
                     title="Share of each group's subscribers reached by calling the top 20%")
        fig.add_vline(x=overall, line_dash="dot", line_color=SKY, annotation_text=f"overall reach {overall:.0%}",
                      annotation_font_color=SKY, annotation_position="bottom right")
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(xaxis_tickformat=".0%", xaxis_title=None, yaxis_title=None, legend_title=None,
                          xaxis_range=[0, max(long["value"].max() * 1.2, overall * 1.2)], height=90 + 58 * len(g))
        st.plotly_chart(fig, theme=None, width="stretch", key="grp_preview")
        table = g.rename(columns={gcol: "Group", "customers": "Customers", "subscribers": "Subscribers",
                                  "called": "Called (top 20%)", "reached": "Subscribers reached",
                                  "recall_at_20": "Reach", "share_called": "Share of group called",
                                  "sub_rate": "Subscription rate"})
        st.dataframe(table.style.format({"Reach": "{:.1%}", "Share of group called": "{:.1%}", "Subscription rate": "{:.1%}"}),
                     hide_index=True, width="stretch")
        st.caption("Groups with fewer than 10 subscribers are hidden. The bank chose whom to call before, so some groups are under-represented.")
    else:
        waiting_notice("group_ranking", "Abdulaziz & Aseel Alamri", "Nov 27")

