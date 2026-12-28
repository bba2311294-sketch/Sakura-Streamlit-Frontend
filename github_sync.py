#for updating new quotes in the csv
import base64
import requests
import streamlit as st

FILE = "sakura_fictional_quotes.csv"


def push_csv():
    try:
        url = f"https://api.github.com/repos/{st.secrets['github_repo']}/contents/{FILE}"
        headers = {"Authorization": f"Bearer {st.secrets['github_token']}"}
        old = requests.get(url, headers=headers, timeout=10)
        old.raise_for_status()
        with open(FILE, "rb") as f:
            content = base64.b64encode(f.read()).decode()
        body = {"message": "Update quotes", "content": content, "sha": old.json()["sha"]}
        requests.put(url, headers=headers, json=body, timeout=10).raise_for_status()
    except Exception as e:
        st.warning(f"Saved in the app, but not to GitHub: {e}")
        st.stop()
