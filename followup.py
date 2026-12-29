# Admin list of pending quotes that the team should follow up
from datetime import date
import streamlit as st
from database import load_quotes
from models import valid_until


def show_followups():
    df = load_quotes()
    pending = df[df.Status == "Pending"].copy()
    pending["Valid_Until"] = pending.Date.apply(valid_until)
    pending["Days_Left"] = pending.Valid_Until.apply(lambda d: (d - date.today()).days)

    active = pending[pending.Days_Left >= 0].sort_values(["Days_Left", "Total"], ascending=[True, False])
    expired = len(pending) - len(active)

    st.subheader("Follow up with these clients")
    st.metric("Money waiting on a reply", f"PKR {active.Total.sum():,.0f}")
    st.dataframe(active[["Quote_ID", "Client Name", "Package", "Total", "Valid_Until", "Days_Left"]],
                 hide_index=True)
    if expired:
        st.warning(f"{expired} pending quote(s) have expired.")
