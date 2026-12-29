# Admin portal for Sakura management only. Run: streamlit run admin.py
import streamlit as st
import runpy
from github_sync import pull_csv
from reports import show_reports
from followup import show_followups

st.set_page_config(page_title="Sakura Admin", page_icon="favicon.png", layout="wide")
st.title("Sakura Admin Portal")

try:
    correct = st.secrets["admin_password"]
except (KeyError, FileNotFoundError):
    st.error("Set admin_password in the app's Secrets first.")
    st.stop()

password = st.text_input("Password", type="password")
if password != correct:
    if password:
        st.error("Wrong password.")
    st.stop()

pull_csv()
show_followups()
runpy.run_path("dashboard.py")
show_reports()
