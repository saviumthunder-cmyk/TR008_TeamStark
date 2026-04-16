import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Mobile Alert Monitor", layout="centered")

st.title("🚨 Mobile Alerts")

st.metric("Critical Alerts", np.random.randint(1, 10))
st.metric("System Health", "Operational", delta="Normal")

st.subheader("Recent Activity")
for i in range(5):
    with st.container():
        st.error(f"Critical Severity - Score: 0.9{i}")
        st.caption("Network timeout detected on backend API.")
        if st.button("Ack", key=f"mob_{i}"):
            st.success("Acknowledged")
