import pandas as pd
import plotly.express as px
import streamlit as st
from database import load_quotes

df = load_quotes()
df["Date"] = pd.to_datetime(df["Date"])

dates = st.date_input("Period", (df.Date.min(), df.Date.max()))
choices = ["Accepted", "Pending", "Rejected"]
statuses = st.multiselect("Status", choices, default=choices)
if len(dates) == 2:
    df = df[df.Date.between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))]
df = df[df.Status.isin(statuses)]
if df.empty:
    st.warning("No quotes match these filters.")
    st.stop()

accepted = df[df.Status == "Accepted"]
a, b, c = st.columns(3)
a.metric("Quotes", len(df), border=True)
b.metric("Accepted revenue", f"PKR {accepted.Total.sum():,.0f}", border=True)
c.metric("Conversion rate", f"{len(accepted) / len(df):.0%}", border=True)

monthly = df.groupby(df.Date.dt.strftime("%Y-%m")).size().reset_index(name="Quotes")
fig = px.line(monthly, x="Date", y="Quotes", markers=True, title="Quote trend by month",
              template="plotly_dark", color_discrete_sequence=["#F06FA4"])
fig.update_xaxes(type="category", title="Month")
st.plotly_chart(fig, theme=None)

colors = {"Logo Creation": "#F06FA4", "Brand Identity": "#974A79",
          "Digital Design": "#80414A", "Packaging Design": "#FFFFFF"}
left, right = st.columns(2)
fig = px.pie(df, names="Category", hole=0.55, title="Quote share",
             template="plotly_dark", color="Category", color_discrete_map=colors)
left.plotly_chart(fig, theme=None)
if not accepted.empty:
    fig = px.pie(accepted, names="Category", values="Total", hole=0.55, title="Revenue share",
                 template="plotly_dark", color="Category", color_discrete_map=colors)
    right.plotly_chart(fig, theme=None)

df["Accepted %"] = (df.Status == "Accepted") * 100
addons = df.assign(Addon=df.Addon.str.split(", ")).explode("Addon")

for data, column, title in [(df, "Discount_Pct", "Conversion by discount"),
                            (addons, "Addon", "Conversion by add-on")]:
    result = data.groupby(column)["Accepted %"].mean().reset_index()
    fig = px.bar(result, x=column, y="Accepted %", title=title,
                 template="plotly_dark", color_discrete_sequence=["#DF8DB1"])
    fig.update_xaxes(type="category")
    st.plotly_chart(fig, theme=None)