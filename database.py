import pandas as pd

CSV = "sakura_fictional_quotes.csv"


def load_quotes():
    df = pd.read_csv(CSV, keep_default_na=False)
    # Older quotes don't have these columns yet
    if "Client_Email" not in df:
        df["Client_Email"] = ""
    if "Client_Budget" not in df:
        df["Client_Budget"] = 0.0
    if "Promo_Code" not in df:
        df["Promo_Code"] = ""
    return df


def next_id():
    nums = load_quotes()["Quote_ID"].str.replace("SQ-", "").astype(int)
    return f"SQ-{nums.max() + 1:03d}"


def save_quote(row):
    df = load_quotes()
    if row["Quote_ID"] in df["Quote_ID"].values:
        raise ValueError(f"{row['Quote_ID']} already exists.")
    pd.concat([df, pd.DataFrame([row])]).to_csv(CSV, index=False)


def update_status(quote_id, status):
    df = load_quotes()
    df.loc[df["Quote_ID"] == quote_id, "Status"] = status
    df.to_csv(CSV, index=False)
