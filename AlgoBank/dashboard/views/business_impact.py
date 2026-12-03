"""Business impact: what the ranking means in calls, subscribers and money. Costs and values are entered by the reader."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.loader import PRIMARY_MODEL, load_clean_data, model_predictions
from utils.theme import AMBER, MUTED, TEAL, VIOLET, apply_theme, explain, hero, info_cards, kpi_row, note, section

apply_theme()
hero("What it means for the bank",
     "Turn the ranking into calls, subscribers and money. Enter your own costs and the page recalculates.", "Business impact")

preds = model_predictions(PRIMARY_MODEL)
if preds is None:
    note("CatBoost's customer-level predictions are needed for this page. Add them and it fills in automatically.")
    st.stop()

r = preds.sort_values("rank").reset_index(drop=True)
y = r["y_true"].to_numpy()
n_test, total_pos = len(r), int(y.sum())
base = total_pos / n_test
cum = np.cumsum(y)


def found_in_top(frac: float) -> float:
    """Share of all subscribers found when calling the top `frac` of the list (from the real test results)."""
    k = max(int(round(n_test * frac)), 1)
    return float(cum[k - 1] / total_pos)


section("Your assumptions")
st.caption("The starting numbers are examples. Replace them with your own.")
c1, c2, c3, c4 = st.columns(4)
with c1:
    n_list = st.number_input("Customers on your list", min_value=1000, max_value=1_000_000, value=10_000, step=1000)
with c2:
    budget = st.slider("Call budget (% of the list)", 5, 50, 20, step=5)
with c3:
    cost = st.number_input("Cost of one call (€)", min_value=0.0, value=5.0, step=0.5)
with c4:
    value = st.number_input("Value of one subscriber (€)", min_value=0.0, value=100.0, step=10.0)

frac = budget / 100
calls = int(round(n_list * frac))
prec_model = found_in_top(frac) * total_pos / max(int(round(n_test * frac)), 1)   # subscribers per call, model order
subs_model = calls * prec_model
subs_random = calls * base
net_model = subs_model * value - calls * cost
net_random = subs_random * value - calls * cost

tab_money, tab_saved, tab_know = st.tabs(["Profit estimate", "Calls saved", "Good to know"])

with tab_money:
    explain(f"If you call the top <b>{budget}%</b> of a list of <b>{n_list:,}</b> customers in the model's order, you can expect about "
            f"<b>{subs_model:,.0f}</b> subscribers. Calling the same number of customers at random would give about <b>{subs_random:,.0f}</b>.", "💶")
    kpi_row([
        {"label": "Calls to make", "value": calls, "fmt": "int", "sub": f"{budget}% of the list"},
        {"label": "Subscribers expected", "value": subs_model, "fmt": "int", "sub": f"random calling: {subs_random:,.0f}"},
        {"label": "Extra subscribers", "value": subs_model - subs_random, "fmt": "int", "sub": "thanks to the ranking"},
        {"label": "Extra profit (€)", "value": (subs_model - subs_random) * value, "fmt": "int", "sub": "vs random, same calls"},
    ])
    grid = np.arange(5, 101, 5)
    def net_at(b: int, ranked: bool) -> float:
        k = max(int(round(n_test * b / 100)), 1)
        rate = float(cum[k - 1] / k) if ranked else base
        c = n_list * b / 100
        return c * rate * value - c * cost
    fig = go.Figure()
    fig.add_scatter(x=grid, y=[net_at(int(b), False) for b in grid], name="Calling at random", mode="lines", line=dict(dash="dot", color=MUTED))
    fig.add_scatter(x=grid, y=[net_at(int(b), True) for b in grid], name="Calling in model order", mode="lines", line=dict(color=TEAL, width=4),
                    fill="tonexty", fillcolor="rgba(46,230,197,.12)")
    fig.add_vline(x=budget, line_dash="dash", line_color=VIOLET, annotation_text=f"your budget {budget}%", annotation_font_color=VIOLET)
    fig.update_layout(title="Net result at each call budget (value of subscribers minus cost of calls)",
                      xaxis_title="% of the list called", yaxis_title=None)
    st.plotly_chart(fig, theme=None, width="stretch", key="net_curve")
    st.caption("The two lines meet at 100%: calling everyone gives the same result in any order. The ranking pays off when you call only part of the list.")

with tab_saved:
    explain("Pick how many of the future subscribers you want to reach. See how many fewer customers you need to call than with random calling.", "📞")
    target = st.slider("Share of all subscribers you want to reach", 10, 80, 50, step=5, format="%d%%") / 100
    k_need = int(np.searchsorted(cum, target * total_pos) + 1)
    frac_need = k_need / n_test
    calls_model, calls_random = frac_need * n_list, target * n_list
    saved = calls_random - calls_model
    kpi_row([
        {"label": "Customers to call (model order)", "value": calls_model, "fmt": "int", "sub": f"{frac_need:.0%} of the list"},
        {"label": "Customers to call (random)", "value": calls_random, "fmt": "int", "sub": f"{target:.0%} of the list"},
        {"label": "Calls saved", "value": saved, "fmt": "int", "sub": f"{saved / calls_random:.0%} fewer calls"},
        {"label": "Money saved on calls (€)", "value": saved * cost, "fmt": "int", "sub": "at your cost per call"},
    ])
    xs = np.arange(5, 101, 5)
    fig = go.Figure()
    fig.add_scatter(x=xs, y=[x / 100 for x in xs], name="Random calling", mode="lines", line=dict(dash="dot", color=MUTED))
    fig.add_scatter(x=xs, y=[found_in_top(x / 100) for x in xs], name="Model order", mode="lines", line=dict(color=TEAL, width=4),
                    fill="tonexty", fillcolor="rgba(46,230,197,.12)")
    fig.add_hline(y=target, line_dash="dash", line_color=AMBER, annotation_text=f"goal {target:.0%}", annotation_font_color=AMBER)
    fig.update_layout(title="Share of subscribers reached vs share of the list called", yaxis_tickformat=".0%",
                      xaxis_title="% of customers called", yaxis_title=None)
    st.plotly_chart(fig, theme=None, width="stretch", key="saved_curve")

with tab_know:
    data = load_clean_data()
    overall = float(data["subscribed"].mean()) if data is not None and "subscribed" in data.columns else None
    info_cards([
        ("🧪", "Tested on the latest customers", f"The results come from the most recent {n_test:,} customers, which the model never saw during training."),
        ("📈", "Yes rate in the test period", f"{base:.1%} said yes in the test period" + (f", against {overall:.1%} over the whole data. Plan with the 'better than random' ratio, not the absolute count." if overall else ".")),
        ("🔢", "Follow the rank", "Call in the order of the list. The score next to each customer is not an exact probability."),
        ("🎯", "20% is a proposal", "Change the call budget to match your team's capacity. The profit estimate updates."),
        ("💶", "Costs are yours", "This dashboard has no real cost or revenue data. Money figures use only the numbers you type in."),
        ("🔍", "Patterns, not causes", "The model finds customers who look like past subscribers. It does not prove why someone subscribes."),
    ])
