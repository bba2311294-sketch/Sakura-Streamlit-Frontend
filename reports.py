import streamlit as st
import matplotlib.pyplot as plt
from database import load_quotes, update_status
from github_sync import pull_csv, push_csv
from invoice import build_invoice

CHART_WIDTH = 450  # pixels: lower = smaller graphs, higher = bigger

STATUS_COLORS = {
    "Accepted" : "#B84E76",
    "Pending" : "#96243B",
    "Rejected" : "#5C3935",
}

CATEGORY_COLORS = ["#80414A", "#986669", "#B84E76", "#DF8DB1", "#5C3935", "#100D06"]

def show(fig):
    with st.container(horizontal_alignment="center"):
        st.pyplot(fig, width=CHART_WIDTH)


def chart(data, title, ylabel, color="#B84E76"):
    fig, ax = plt.subplots()
    data.plot(kind="bar", ax=ax, color=color)
    ax.set(title=title, ylabel=ylabel, xlabel="")
    fig.tight_layout()
    show(fig)
    plt.close(fig)


def rate(s):
    return (s == "Accepted").mean() * 100


# Columns shown in the main table; everything else goes under "View details"
MAIN_COLUMNS = ["Client Name", "Client_Email", "Package", "Total"]
LABELS = {
    "Quote_ID": "Quote ID", "Client Name": "Name", "Client_Email": "Email",
    "Addon": "Add-on", "Total": "Total price (PKR)", "Base_Price": "Base price",
    "Addon_Price": "Add-on price", "Discount_Pct": "Discount %",
    "Client_Budget": "Client budget", "Promo_Code": "Promo code",
    "Over_Budget_By": "Over budget by",
}


def show_quotes(table):
    st.dataframe(table[MAIN_COLUMNS].rename(columns=LABELS), hide_index=True)
    with st.expander("View details"):
        names = dict(zip(table.Quote_ID, table["Client Name"]))
        qid = st.selectbox("Select a quote", list(names),
                           format_func=lambda q: f"{q} - {names[q]}")
        if qid:
            extra = table[table.Quote_ID == qid].drop(columns=MAIN_COLUMNS).iloc[0]
            st.table({LABELS.get(k, k): str(v) if str(v) else "-" for k, v in extra.items()})
            quote = table[table.Quote_ID == qid].iloc[0]
            st.download_button("Download invoice (PDF)", data=build_invoice(quote),
                               file_name=f"{qid}_admin_invoice.pdf", mime="application/pdf")


def show_reports():
    df = load_quotes()

    st.subheader("Client quotes")
    table = df.copy()
    over = (table.Total - table.Client_Budget).clip(lower=0)
    table["Over_Budget_By"] = over.where(table.Client_Budget > 0, 0)
    show_quotes(table)

    st.subheader("Recommendation")
    used = df.assign(Addon=df.Addon.str.split(", ")).explode("Addon")
    stats = used[used.Addon != "None"].groupby("Addon").Status.agg(Quotes="size", Rate=rate)
    stats = stats[stats.Quotes >= 5].sort_values("Rate")
    if len(stats) >= 2:
        best, worst = stats.index[-1], stats.index[0]
        st.info(f"Suggest {best} to clients ({stats.Rate[best]:.0f}% of quotes with it were accepted) "
                f"and review {worst} ({stats.Rate[worst]:.0f}%). Based on a small, fictional sample.")

    st.metric("Average quote value", f"PKR {df.Total.mean():,.0f}")
    st.dataframe(df.groupby("Package").agg(
        Quotes=("Total", "size"), Average=("Total", "mean"),
        Conversion_pct=("Status", rate)))
   
    qid = st.selectbox("Quote to update", df.Quote_ID)
    new = st.selectbox("New status", ["Accepted", "Pending", "Rejected"])
    if st.button("Update status"):
        pull_csv()
        update_status(qid, new)
        if push_csv() is False:
            st.error("Saved here, but not to GitHub.")
        else:
            st.rerun()
