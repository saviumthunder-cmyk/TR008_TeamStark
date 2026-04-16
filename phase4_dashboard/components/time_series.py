import streamlit as st
import plotly.graph_objects as go
import pandas as pd

def render_time_series(timeline_data, volume_data, severity_data, threshold=0.85):
    st.subheader("📈 Anomaly Timeline")
    
    tab1, tab2, tab3 = st.tabs(["Anomaly Scores", "Log Volume", "Severity Distribution"])
    
    with tab1:
        if not timeline_data.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=timeline_data['timestamp'],
                y=timeline_data['anomaly_score'],
                mode='lines+markers',
                name='Anomaly Score',
                line=dict(color='red', width=2),
                marker=dict(size=4)
            ))
            fig.add_hline(y=threshold, line_dash="dash", line_color="orange",
                         annotation_text=f"Threshold ({threshold:.2f})")
            fig.update_layout(title="Anomaly Detection Scores Over Time", height=400)
            st.plotly_chart(fig, use_container_width=True)
            
    with tab2:
        if not volume_data.empty:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=volume_data['timestamp'],
                y=volume_data['log_count'],
                name='Log Volume',
                marker_color='lightblue'
            ))
            anomaly_times = volume_data[volume_data['has_anomaly'] == True]
            if not anomaly_times.empty:
                fig.add_trace(go.Scatter(
                    x=anomaly_times['timestamp'],
                    y=anomaly_times['log_count'],
                    mode='markers',
                    name='Anomaly Detected',
                    marker=dict(color='red', size=10, symbol='x')
                ))
            st.plotly_chart(fig, use_container_width=True)
            
    with tab3:
        if not severity_data.empty:
            pivot = severity_data.pivot_table(index='hour', columns='severity', values='count', fill_value=0)
            fig = go.Figure(data=go.Heatmap(
                z=pivot.values,
                x=pivot.columns,
                y=pivot.index,
                colorscale='RdYlGn_r'
            ))
            fig.update_layout(title="Severity Distribution by Hour", height=400)
            st.plotly_chart(fig, use_container_width=True)
