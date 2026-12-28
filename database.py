import pandas as pd

CSV = "sakura_fictional_quotes.csv"


def load_quotes():
    return pd.read_csv(CSV, keep_default_na=False)


def next_id():
    nums = load_quotes()["Quote_ID"].str.replace("SQ-", "").astype(int)
    return f"SQ-{nums.max() + 1:03d}"


def save_quote(row):
    if row["Quote_ID"] in load_quotes()["Quote_ID"].values:
        raise ValueError(f"{row['Quote_ID']} already exists.")
    pd.DataFrame([row]).to_csv(CSV, mode="a", header=False, index=False)


def update_status(quote_id, status):
    df = load_quotes()
    df.loc[df["Quote_ID"] == quote_id, "Status"] = status
    df.to_csv(CSV, index=False)

if "quote_id" not in st.session_state:
    st.session_state.quote_id = next_id()
quote_id = st.text_input("Quote ID", key="quote_id")
st.button("New quote", on_click=lambda: st.session_state.update(quote_id=next_id()))
