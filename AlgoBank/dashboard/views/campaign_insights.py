"""Campaign KPIs and EDA insights from the cleaned dataset."""
import pandas as pd
import plotly.express as px
from plotly.subplots import make_subplots
import streamlit as st

from utils.loader import MONTH_ORDER, add_age_group, load_clean_data, no_data_notice
from utils.theme import MUTED, TEAL, VIOLET, apply_theme, explain, hero, kpi_row, note, section

apply_theme()
hero("Who says yes?", "Which customers, in which months, and after which earlier experience, are most likely to subscribe.", "Campaign insights")
explain("Bars above the dotted line do better than average. Use <b>Filters</b> to look at one type of customer.", "📊")

df = load_clean_data()
if df is None or "subscribed" not in df.columns:
    no_data_notice()
    st.stop()

df = add_age_group(df)
overall = df["subscribed"].mean()

with st.popover("Filters", icon=":material/tune:"):
    filtered = df
    for col in ["job", "marital", "education", "contact"]:
        if col in df.columns:
            options = sorted(df[col].dropna().astype(str).unique())
            chosen = st.multiselect(col.capitalize(), options)
            if chosen:
                filtered = filtered[filtered[col].astype(str).isin(chosen)]

if filtered.empty:
    st.warning("No customers match these filters.")
    st.stop()

rate = float(filtered["subscribed"].mean())
diff = (rate - overall) * 100
kpi_row([
    {"label": "Customers in view", "value": len(filtered), "fmt": "int",
     "sub": "all customers" if len(filtered) == len(df) else f"{len(filtered) / len(df):.0%} of all"},
    {"label": "Yes rate", "value": rate, "fmt": "pct",
     "sub": "across all customers" if len(filtered) == len(df) else f"{diff:+.1f} pts vs all"},
    {"label": "Typical balance (€)", "value": float(filtered["balance"].median()), "fmt": "int", "sub": "the middle customer"},
])


def rate_by(col: str, order=None, min_n: int = 30) -> pd.DataFrame:
    g = filtered.groupby(col, observed=True)["subscribed"].agg(rate="mean", n="size").reset_index()
    g = g[g["n"] >= min_n]
    g[col] = g[col].astype(str)
    if order is not None:
        g[col] = pd.Categorical(g[col], categories=[o for o in order if o in set(g[col])], ordered=True)
        g = g.sort_values(col)
    else:
        g = g.sort_values("rate", ascending=False)
    g["vs overall"] = (g["rate"] >= overall).map({True: "Above overall", False: "Below overall"})
    return g


def rate_chart(col: str, title: str, order=None, horizontal=False):
    g = rate_by(col, order)
    kw = dict(x="rate", y=col, orientation="h") if horizontal else dict(x=col, y="rate")
    if horizontal:
        labels = g["rate"].map("{:.1%}".format) + "  ·  n=" + g["n"].map("{:,}".format)
    else:
        labels = g["rate"].map("{:.1%}".format)
        # customer count goes under each category name, so it stays readable
        g = g.copy()
        g["tick"] = g[col].astype(str) + "<br><span style='font-size:10px;color:#8A93AD'>n=" + g["n"].map("{:,}".format) + "</span>"
    fig = px.bar(g, **kw, color="vs overall", text=labels,
                 color_discrete_map={"Above overall": TEAL, "Below overall": VIOLET},
                 hover_data={"n": ":,", "rate": ":.1%", "vs overall": False}, title=title,
                 category_orders={col: [str(c) for c in g[col]]})
    fig.update_traces(textposition="outside", cliponaxis=False, textfont_color="#E6EAF5")
    if horizontal:
        fig.add_vline(x=overall, line_dash="dot", line_color=MUTED)
        fig.update_layout(xaxis_tickformat=".0%", xaxis_title=None, yaxis_title=None,
                          xaxis_range=[0, g["rate"].max() * 1.4],
                          yaxis=dict(categoryorder="total ascending"), height=480)
    else:
        fig.add_hline(y=overall, line_dash="dot", line_color=MUTED)
        fig.update_xaxes(tickmode="array", tickvals=list(g[col].astype(str)), ticktext=list(g["tick"]))
        fig.update_layout(yaxis_tickformat=".0%", yaxis_title=None, xaxis_title=None,
                          yaxis_range=[0, g["rate"].max() * 1.18])
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, theme=None, width="stretch", key=f"rate_{col}")


tab_when, tab_who, tab_calls = st.tabs(["When", "Which customers", "How many calls"])

with tab_when:
    explain("Which months and which earlier experiences lead to a yes.")
    left, right = st.columns(2)
    with left:
        rate_chart("month", "Yes rate by month", order=MONTH_ORDER)
    with right:
        rate_chart("poutcome", "Yes rate by previous-campaign outcome")

    vol = filtered.groupby("month").size().reindex(MONTH_ORDER).dropna().reset_index(name="contacts")
    g = rate_by("month", MONTH_ORDER, min_n=1)
    combo = vol.merge(g[["month", "rate"]].astype({"month": str}), on="month")
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08, row_heights=[0.5, 0.5],
                        subplot_titles=("Contacts per month", "Subscription rate per month"))
    fig.add_bar(x=combo["month"], y=combo["contacts"], marker_color=VIOLET, name="Contacts",
                text=combo["contacts"].map("{:,}".format), textposition="outside", cliponaxis=False, row=1, col=1)
    fig.add_scatter(x=combo["month"], y=combo["rate"], mode="lines+markers", name="Subscription rate",
                    line=dict(color=TEAL, width=3), marker=dict(size=9), row=2, col=1)
    fig.add_hline(y=overall, line_dash="dot", line_color=MUTED, row=2, col=1)
    fig.update_yaxes(title_text=None, row=1, col=1, range=[0, combo["contacts"].max() * 1.2])
    fig.update_yaxes(title_text=None, tickformat=".0%", row=2, col=1)
    fig.update_layout(title="Busy months vs successful months", showlegend=False, height=560)
    fig.update_annotations(font=dict(color="#C9CFE0", size=13))
    st.plotly_chart(fig, theme=None, width="stretch", key="volume_vs_rate")

with tab_who:
    explain("Which kinds of customers say yes most often.")
    left, right = st.columns(2)
    with left:
        rate_chart("age_group", "Yes rate by age group", order=[str(x) for x in df["age_group"].cat.categories])
    with right:
        rate_chart("job", "Yes rate by job", horizontal=True)

with tab_calls:
    explain("Does calling the same customer again and again still pay off?")
    camp = filtered.assign(calls=filtered["campaign"].clip(upper=10))
    g = camp.groupby("calls")["subscribed"].agg(rate="mean", n="size").reset_index()
    fig = px.line(g, x="calls", y="rate", markers=True, hover_data={"n": ":,"},
                  title="Yes rate by number of calls in this campaign (10 = 10+)")
    fig.update_traces(line=dict(color=TEAL, width=3, shape="linear"), marker=dict(size=10, color=TEAL),
                      fill="tozeroy", fillcolor="rgba(46,230,197,.10)")
    fig.update_layout(yaxis_tickformat=".0%", yaxis_title=None, xaxis_title="Calls to this customer in the campaign")
    st.plotly_chart(fig, theme=None, width="stretch", key="calls_curve")

st.caption("n = customers in the group · dotted line = overall yes rate · groups under 30 customers hidden · patterns, not proven causes.")
