import streamlit as st
import pandas as pd
import plotly.express as px

def render_feedback_analytics():
    st.subheader("📝 User Feedback Analytics")
    
    feedback = st.session_state.get('feedback', [])
    
    col1, col2, col3 = st.columns(3)
    
    col1.metric("Total Feedback", len(feedback))
    fp_count = sum(1 for f in feedback if f.get('type') == 'false_positive')
    col2.metric("False Positives Reported", fp_count)
    accuracy = sum(1 for f in feedback if f.get('correct', True)) / max(len(feedback), 1)
    col3.metric("User Agreement", f"{accuracy:.1%}")
    
    if feedback:
        df = pd.DataFrame(feedback)
        if 'timestamp' in df.columns:
            fig = px.scatter(df, x='timestamp', y='correct', color='correct')
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No feedback collected yet.")
