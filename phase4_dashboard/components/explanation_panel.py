import streamlit as st
import plotly.graph_objects as go
import pandas as pd

def render_explanation_panel(alert):
    st.subheader("🔍 Anomaly Deep Dive")
    
    if alert is None:
        st.info("Select an alert from the Live Alerts tab to view details.")
        return
        
    explanation = alert.get('explanation', {})
    factors = explanation.get('contributing_factors', [])
    
    if factors:
        st.markdown("### Feature Importance")
        labels = [f['feature'] for f in factors]
        values = [f['impact'] for f in factors]
        fig = go.Figure(go.Waterfall(
            name="Impact",
            orientation="v",
            measure=["relative"] * len(factors),
            x=labels,
            y=values,
            text=[f"{v:.3f}" for v in values]
        ))
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
        
    st.info(f"💡 **Recommended Action:** {explanation.get('recommended_action', 'Investigate log manually')}")
    
    st.markdown("### Raw Features Snapshot")
    params = alert.get('parameters', {})
    if params:
        st.json(params)
