"""PhonePe Pulse dashboard. Run with: streamlit run app.py"""
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA = Path(__file__).parent / "data"
BLUES = ["#eef5fe", "#338ced", "#0e3d7e"]
st.set_page_config(page_title="PhonePe Pulse", layout="wide")


@st.cache_data
def load():
    def read(name):
        d = pd.read_csv(DATA / f"{name}.csv")
        d["state"] = (d.state.str.replace("-", " ").str.replace("&", "and").str.title().str.replace(" And ", " and "))
        if "district" in d:
            d["district"] = d.district.str.replace(" district", "").str.title()
        d["period"] = d.year.astype(str) + " Q" + d.quarter.astype(str)
        return d
    names = ["map_transaction", "aggregated_transaction", "aggregated_user", "aggregated_merchant"]
    return [read(n) for n in names] + [json.load(open(DATA / "india_states.geojson"))]


tx, mix, users, merchants, geo = load()

st.title("PhonePe Pulse: digital payments in India")
with st.sidebar:
    st.header("Filters")
    year = st.selectbox("Year", sorted(tx.year.unique(), reverse=True), index=1)
    quarters = sorted(tx[tx.year == year].quarter.unique())
    quarter = st.selectbox("Quarter", ["Full year"] + [f"Q{q}" for q in quarters])
    metric = st.radio("Metric", ["Value", "Transactions", "Registered users", "Users per merchant"])
    state = st.selectbox("State", ["All India"] + sorted(tx.state.unique()))
    st.caption("Source: PhonePe Pulse. One app, not all UPI payments. 2026 covers Q1 and Q2 only.")

qs = quarters if quarter == "Full year" else [int(quarter[1])]


def pick(d, qlist=qs):
    d = d[(d.year == year) & d.quarter.isin(qlist)]
    return d if state == "All India" else d[d.state == state]


# User and merchant numbers are running totals, so use the last quarter in the selection.
t, u, m = pick(tx), pick(users, qs[-1:]), pick(merchants, qs[-1:])
value, count = t.amount.sum(), t["count"].sum()
k = st.columns(4)
k[0].metric("Value (₹ lakh crore)", f"{value / 1e12:,.2f}")
k[1].metric("Transactions (billion)", f"{count / 1e9:,.2f}")
k[2].metric("Average transaction", f"₹{value / count:,.0f}")
k[3].metric("Users per merchant", f"{u.registered_count.sum() / max(m.registered_count.sum(), 1):,.1f}")

sel = tx[(tx.year == year) & tx.quarter.isin(qs)].groupby("state")[["amount", "count"]].sum()
last = lambda d: d[(d.year == year) & (d.quarter == qs[-1])].set_index("state").registered_count
S = pd.DataFrame({"Value": sel.amount / 1e12, "Transactions": sel["count"] / 1e9, "Registered users": last(users) / 1e6})
S["Users per merchant"] = last(users) / last(merchants)
unit = {"Value": "₹ lakh crore", "Transactions": "billion", "Registered users": "million", "Users per merchant": "ratio"}[metric]

left, right = st.columns([1.3, 1])
with left:
    f = px.choropleth(S.reset_index(), geojson=geo, locations="state", color=metric, color_continuous_scale=BLUES,
                      labels={metric: unit}, title=f"{metric} by state ({unit})")
    f.update_geos(visible=False, projection_type="mercator", lonaxis_range=[67, 98.5], lataxis_range=[6, 37.5])
    f.update_layout(margin=dict(l=0, r=0, t=40, b=0), height=520)
    st.plotly_chart(f, width="stretch")
with right:
    if state == "All India":
        top = S[metric].nlargest(10).sort_values().reset_index()
        f = px.bar(top, x=metric, y="state", orientation="h", title=f"Top 10 states: {metric} ({unit})")
    else:
        top = (t.groupby("district").amount.sum() / 1e7).nlargest(10).sort_values().rename("₹ crore").reset_index()
        f = px.bar(top, x="₹ crore", y="district", orientation="h", title=f"Top districts in {state} by value (₹ crore)")
    f.update_traces(marker_color="#257de0")
    f.update_layout(height=520, yaxis_title=None, margin=dict(t=40))
    st.plotly_chart(f, width="stretch")

a = tx if state == "All India" else tx[tx.state == state]
trend = (a.groupby("period").amount.sum() / 1e12).rename("₹ lakh crore").reset_index()
b = mix if state == "All India" else mix[mix.state == state]
share = b.groupby(["year", "transaction_type"])["count"].sum().unstack()
share = (share.div(share.sum(axis=1), axis=0) * 100).stack().rename("Share %").reset_index()
share["year"] = share.year.astype(str)
c1, c2 = st.columns(2)
f = px.line(trend, x="period", y="₹ lakh crore", title=f"Quarterly value: {state}")
f.update_traces(line_color="#257de0")
c1.plotly_chart(f, width="stretch")
c2.plotly_chart(px.bar(share, x="year", y="Share %", color="transaction_type", title=f"What people pay for: {state}",
                       color_discrete_map={"Retail": "#257de0", "P2P": "#f47230", "Utility": "#00b894"},
                       category_orders={"transaction_type": ["Retail", "P2P", "Utility"]},
                       labels={"transaction_type": "Type"}), width="stretch")
with st.expander("Show the numbers behind the map"):
    st.dataframe(S.round(2).sort_values(metric, ascending=False), width="stretch")
