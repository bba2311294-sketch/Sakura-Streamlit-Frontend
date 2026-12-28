import streamlit as st
import matplotlib.pyplot as plt
from database import load_quotes, update_status


def chart(data, title, ylabel):
    fig, ax = plt.subplots()
    data.plot(kind="bar", ax=ax)
    ax.set(title=title, ylabel=ylabel, xlabel="")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def rate(s):
    return (s == "Accepted").mean() * 100


def show_reports():
    df = load_quotes()
    st.metric("Average quote value", f"PKR {df.Total.mean():,.0f}")
    st.dataframe(df.groupby("Package").agg(
        Quotes=("Total", "size"), Average=("Total", "mean"),
        Conversion_pct=("Status", rate)))
    chart(df[df.Status == "Accepted"].groupby("Category").Total.sum(),
          "Accepted revenue by category", "PKR")
    chart(df.Status.value_counts(), "Quotes by status", "Quotes")
    chart(df.groupby("Discount_Pct").Status.apply(rate),
          "Conversion by discount slab", "%")
    addons = df.assign(Addon=df.Addon.str.split(", ")).explode("Addon")
    chart(addons.groupby("Addon").Status.apply(rate), "Conversion by add-on", "%")

    qid = st.selectbox("Quote to update", df.Quote_ID)
    new = st.selectbox("New status", ["Accepted", "Pending", "Rejected"])
    if st.button("Update status"):
        update_status(qid, new)
        st.rerun()
