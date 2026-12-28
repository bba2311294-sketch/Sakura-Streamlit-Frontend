import streamlit as st
import matplotlib.pyplot as plt
from database import load_quotes, update_status

STATUS_COLORS = {
    "Accepted" : "#2E8B57",
    "Pending" : "#E69F00",
    "Rejected" : "#C0392B",
}

CATEGORY_COLORS = ["#D96B9A", "#5B8FF9", "#5AD8A6", "#F6BD16", "#9270CA", "#6DC8EC"]

def chart(data, title, ylabel, color="#4C72B0"):
    fig, ax = plt.subplots()
    data.plot(kind="bar", ax=ax, color=color)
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
    accepted_by_cat = df[df.Status == "Accepted"].groupby("Category").Total.sum()
    status_counts = df.Status.value_counts()
    chart(accepted_by_cat, "Accepted revenue by category", "PKR", color="#D96B9A")
    chart(status_counts, "Quotes by status", "Quotes",
          color=[STATUS_COLORS.get(k, "#4C72B0") for k in status_counts.index])
    chart(df.groupby("Discount_Pct").Status.apply(rate),
          "Conversion by discount slab", "%", color="#3B82F6")
    addons = df.assign(Addon=df.Addon.str.split(", ")).explode("Addon")
    chart(addons.groupby("Addon").Status.apply(rate), "Conversion by add-on", "%", color="#8B5CF6")

    fig, ax = plt.subplots()
    ax.pie(
        status_counts.values,
        labels=status_counts.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=[STATUS_COLORS.get(k, "#4C72B0") for k in status_counts.index],
    )
    ax.set_title("Quotes share by status")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    fig, ax = plt.subplots()
    ax.pie(
        accepted_by_cat.values,
        labels=accepted_by_cat.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=CATEGORY_COLORS[: len(accepted_by_cat)],
    )
    ax.set_title("Accepted revenue share by category (PKR)")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    qid = st.selectbox("Quote to update", df.Quote_ID)
    new = st.selectbox("New status", ["Accepted", "Pending", "Rejected"])
    if st.button("Update status"):
        update_status(qid, new)
        st.rerun()
