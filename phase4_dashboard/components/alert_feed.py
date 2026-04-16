import streamlit as st
import pandas as pd

def render_realtime_alerts(alerts_df: pd.DataFrame):
    """Live-updating alerts table"""
    st.subheader("🚨 Real-Time Anomaly Alerts")
    
    if alerts_df.empty:
        st.info("No anomalies detected in selected time range ✅")
        return
    
    for idx, alert in alerts_df.iterrows():
        severity_color = {
            "Critical": "🔴",
            "High": "🟠", 
            "Medium": "🟡",
            "Low": "🔵"
        }.get(alert['severity'], "⚪")
        
        with st.expander(f"{severity_color} [{alert['severity']}] {alert['timestamp']} - Score: {alert['score']:.2f}"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.code(alert.get('log_snippet', 'N/A'), language="log")
                st.markdown(f"**Template:** `{alert.get('template_id', 'N/A')}`")
                
                explanation = alert.get('explanation', {})
                st.markdown(f"**Explanation:** {explanation.get('primary_cause', 'Unknown')}")
                
                if explanation.get('contributing_factors'):
                    st.markdown("**Contributing Factors:**")
                    factors_df = pd.DataFrame(explanation['contributing_factors'])
                    if not factors_df.empty and 'feature' in factors_df.columns:
                        st.bar_chart(factors_df.set_index('feature')['impact'])
            
            with col2:
                col_ack, col_fp = st.columns(2)
                with col_ack:
                    if st.button("✅ Ack", key=f"ack_{idx}"):
                        st.session_state[f'ack_{idx}'] = True
                        st.rerun()
                with col_fp:
                    if st.button("❌ FP", key=f"fp_{idx}"):
                        st.session_state.feedback.append({
                            'id': alert['id'],
                            'type': 'false_positive',
                            'correct': False
                        })
                        st.success("Recorded!")
                        st.rerun()
                
                new_severity = st.select_slider(
                    "Severity",
                    options=["Low", "Medium", "High", "Critical"],
                    value=alert['severity'],
                    key=f"sev_{idx}"
                )
                
                if st.button("🔍 Deep Dive", key=f"dd_{idx}"):
                    st.session_state.selected_alert = alert
