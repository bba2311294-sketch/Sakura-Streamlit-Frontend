# Keeps the client app and the admin app using the same CSV, stored on GitHub
import base64
import requests
import streamlit as st

FILE = "sakura_fictional_quotes.csv"


def _github():
    url = f"https://api.github.com/repos/{st.secrets['github_repo']}/contents/{FILE}"
    headers = {"Authorization": f"Bearer {st.secrets['github_token']}"}
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    return url, headers, response.json()


def pull_csv():
    # Downloads the latest quotes; if that fails, the local copy is used
    try:
        data = _github()[2]
        with open(FILE, "wb") as f:
            f.write(base64.b64decode(data["content"]))
    except Exception as e:
        print("GitHub download skipped:", e)


def push_csv():
    # True = uploaded, False = failed, None = GitHub not set up (e.g. on a laptop)
    try:
        if "github_token" not in st.secrets:
            return None
    except FileNotFoundError:
        return None
    try:
        url, headers, old = _github()
        with open(FILE, "rb") as f:
            content = base64.b64encode(f.read()).decode()
        body = {"message": "Update quotes", "content": content, "sha": old["sha"]}
        requests.put(url, headers=headers, json=body, timeout=10).raise_for_status()
        return True
    except Exception as e:
        print("GitHub upload failed:", e)
        return False
