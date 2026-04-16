import streamlit as st
import pandas as pd

def render_metrics_dashboard(metrics: dict):
    """Top-level metrics cards"""
    st.subheader("📊 Model Performance Analytics")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>🚨 Active Alerts</h3>
            <h2>{metrics.get('active_alerts', 0)}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        fpr = metrics.get('fpr_24h', 0)
        color = "lightgreen" if fpr < 5 else "orange"
        st.markdown(f"""
        <div class="metric-card">
            <h3>📊 FPR (24h)</h3>
            <h2 style="color: {color}">{fpr:.1f}%</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>🎯 Precision</h3>
            <h2>{metrics.get('precision', 0):.1f}%</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <h3>⚡ Recall</h3>
            <h2>{metrics.get('recall', 0):.1f}%</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <h3>⏱️ Latency</h3>
            <h2>{metrics.get('latency_ms', 0)}ms</h2>
        </div>
        """, unsafe_allow_html=True)
