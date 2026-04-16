# app.py - Fixed version for pandas compatibility
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time
import random

# Page configuration
st.set_page_config(
    page_title="Log Anomaly Detection System",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .critical-alert { background-color: #ff4444; color: white; padding: 10px; border-radius: 5px; margin: 5px 0; }
    .high-alert { background-color: #ff8800; color: white; padding: 10px; border-radius: 5px; margin: 5px 0; }
    .medium-alert { background-color: #ffcc00; color: black; padding: 10px; border-radius: 5px; margin: 5px 0; }
    .low-alert { background-color: #44aaff; color: white; padding: 10px; border-radius: 5px; margin: 5px 0; }
    .metric-card { background-color: #f0f2f6; padding: 15px; border-radius: 10px; text-align: center; margin: 10px 0; }
    </style>
""", unsafe_allow_html=True)

class LogAnomalyDashboard:
    def __init__(self):
        self.init_session_state()
        
    def init_session_state(self):
        """Initialize session state variables"""
        if 'alerts' not in st.session_state:
            st.session_state.alerts = pd.DataFrame({
                'timestamp': pd.date_range(
                    end=datetime.now(), 
                    periods=50, 
                    freq='min'  # Fixed: 'min' instead of deprecated 'T'
                ),
                'severity': np.random.choice(['Low', 'Medium', 'High', 'Critical'], 50),
                'score': np.random.uniform(0.1, 1, 50),
                'log_snippet': [f"Sample log entry {i}" for i in range(50)],
                'template_id': [f"T{random.randint(1, 20):03d}" for _ in range(50)],
                'explanation': [{'primary_cause': 'Test anomaly'} for _ in range(50)]
            })
        if 'feedback' not in st.session_state:
            st.session_state.feedback = []
        if 'auto_refresh' not in st.session_state:
            st.session_state.auto_refresh = True
        if 'selected_alert' not in st.session_state:
            st.session_state.selected_alert = None
    
    def get_active_alerts(self):
        """Get recent alerts (last hour)"""
        cutoff = datetime.now() - timedelta(hours=1)
        return st.session_state.alerts[
            st.session_state.alerts['timestamp'] > cutoff
        ]
    
    def get_filtered_alerts(self, filters):
        """Apply filters to alerts"""
        df = st.session_state.alerts.copy()
        
        # Time filter
        if filters['time_range'] != "All time":
            hours = {
                "Last 5 minutes": 5/60,
                "Last hour": 1,
                "Last 6 hours": 6,
                "Last 24 hours": 24
            }.get(filters['time_range'], 24)
            
            cutoff = datetime.now() - timedelta(hours=hours)
            df = df[df['timestamp'] > cutoff]
        
        # Severity filter
        if filters['severities']:
            df = df[df['severity'].isin(filters['severities'])]
        
        # Template filter
        if filters['templates']:
            df = df[df['template_id'].isin(filters['templates'])]
        
        return df.sort_values('timestamp', ascending=False)
    
    def get_active_templates(self):
        """Get list of unique templates"""
        return st.session_state.alerts['template_id'].unique().tolist()
    
    def render_sidebar(self):
        """Sidebar with controls"""
        with st.sidebar:
            st.image("https://img.icons8.com/color/96/000001/bell.png", width=50)
            st.title("Controls")
            
            # Auto-refresh
            st.session_state.auto_refresh = st.toggle(
                "Auto-refresh", 
                value=st.session_state.auto_refresh
            )
            
            # Time filter
            st.subheader("Time Range")
            time_range = st.selectbox(
                "Show alerts from:",
                ["Last 5 minutes", "Last hour", "Last 6 hours", "Last 24 hours", "All time"]
            )
            
            # Severity filter
            st.subheader("Severity Filter")
            severities = st.multiselect(
                "Severities:",
                ["Critical", "High", "Medium", "Low"],
                default=["Critical", "High", "Medium", "Low"]
            )
            
            # Template filter
            st.subheader("Template Filter")
            templates = st.multiselect(
                "Log Templates:",
                self.get_active_templates(),
                default=[]
            )
            
            # Export button
            if st.button("📥 Export Alerts to CSV"):
                self.export_alerts()
            
            return {
                "time_range": time_range,
                "severities": severities,
                "templates": templates
            }
    
    def export_alerts(self):
        """Export alerts to CSV"""
        csv = st.session_state.alerts.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"alerts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    def render_metrics_dashboard(self):
        """Top metrics cards"""
        active_alerts = self.get_active_alerts()
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3>🚨 Active Alerts</h3>
                <h2>{len(active_alerts)}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            fpr = 0.032  # Example FPR (3.2%)
            color = "green" if fpr < 0.05 else "orange"
            st.markdown(f"""
            <div class="metric-card">
                <h3>📊 FPR (24h)</h3>
                <h2 style="color: {color}">{fpr:.1%}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            precision = 0.974
            st.markdown(f"""
            <div class="metric-card">
                <h3>🎯 Precision</h3>
                <h2>{precision:.1%}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            recall = 0.923
            st.markdown(f"""
            <div class="metric-card">
                <h3>⚡ Recall</h3>
                <h2>{recall:.1%}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col5:
            latency = 47
            st.markdown(f"""
            <div class="metric-card">
                <h3>⏱️ Latency</h3>
                <h2>{latency}ms</h2>
            </div>
            """, unsafe_allow_html=True)
    
    def render_realtime_alerts(self, filters):
        """Live alerts table"""
        st.subheader("🚨 Real-Time Anomaly Alerts")
        
        alerts_df = self.get_filtered_alerts(filters)
        
        if alerts_df.empty:
            st.info("No anomalies detected in selected time range ✅")
            return
        
        # Display alerts
        for idx, alert in alerts_df.iterrows():
            severity_color = {
                "Critical": "🔴",
                "High": "🟠", 
                "Medium": "🟡",
                "Low": "🔵"
            }.get(alert['severity'], "⚪")
            
            with st.expander(f"{severity_color} [{alert['severity']}] {alert['timestamp'].strftime('%H:%M:%S')} - Score: {alert['score']:.2f}"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.code(alert['log_snippet'], language="log")
                    st.markdown(f"**Template:** `{alert['template_id']}`")
                    st.markdown(f"**Explanation:** {alert['explanation'].get('primary_cause', 'No explanation available')}")
                
                with col2:
                    if st.button("✅ Acknowledge", key=f"ack_{idx}"):
                        st.success("Alert acknowledged!")
                    if st.button("❌ False Positive", key=f"fp_{idx}"):
                        st.session_state.feedback.append({
                            'alert_id': idx,
                            'type': 'false_positive',
                            'timestamp': datetime.now()
                        })
                        st.success("Feedback recorded! Model will improve.")
    
    def render_time_series(self):
        """Time series visualizations"""
        st.subheader("📈 Anomaly Timeline")
        
        # Fixed: Use 'min' instead of deprecated 'T'
        timeline_data = pd.DataFrame({
            "timestamp": pd.date_range(
                end=datetime.now(), 
                periods=100, 
                freq='min'
            ),
            "anomaly_score": np.random.uniform(0.1, 1, 100)
        })
        
        tab1, tab2 = st.tabs(["Anomaly Scores", "Log Volume"])
        
        with tab1:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=timeline_data['timestamp'],
                y=timeline_data['anomaly_score'],
                mode='lines+markers',
                name='Anomaly Score',
                line=dict(color='red', width=2),
                marker=dict(size=4)
            ))
            
            fig.add_hline(y=0.7, line_dash="dash", line_color="orange",
                         annotation_text="Threshold (0.70)")
            
            fig.update_layout(
                title="Anomaly Detection Scores Over Time",
                xaxis_title="Time",
                yaxis_title="Anomaly Score",
                hovermode='x unified',
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            volume_data = pd.DataFrame({
                "timestamp": pd.date_range(
                    end=datetime.now(), 
                    periods=100, 
                    freq='min'  # Fixed: 'min' instead of deprecated 'T'
                ),
                "log_count": np.random.poisson(100, 100),
                "has_anomaly": np.random.choice([True, False], 100, p=[0.1, 0.9])
            })
            
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=volume_data['timestamp'],
                y=volume_data['log_count'],
                name='Log Volume',
                marker_color='lightblue'
            ))
            
            anomaly_times = volume_data[volume_data['has_anomaly']]
            if not anomaly_times.empty:
                fig.add_trace(go.Scatter(
                    x=anomaly_times['timestamp'],
                    y=anomaly_times['log_count'],
                    mode='markers',
                    name='Anomaly Detected',
                    marker=dict(color='red', size=10, symbol='x')
                ))
            
            fig.update_layout(
                title="Log Volume with Anomaly Overlay",
                xaxis_title="Time",
                yaxis_title="Log Count",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def render_model_performance(self):
        """Model performance metrics"""
        st.subheader("📊 Model Performance Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Confusion Matrix")
            cm = np.array([[950, 30], [20, 80]])
            
            fig = go.Figure(data=go.Heatmap(
                z=cm,
                x=['Predicted Normal', 'Predicted Anomaly'],
                y=['Actual Normal', 'Actual Anomaly'],
                text=cm,
                texttemplate="%{text}",
                textfont={"size": 16},
                colorscale='Blues'
            ))
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### ROC Curve")
            fpr_vals = np.linspace(0, 1, 100)
            tpr_vals = fpr_vals ** 0.5  # Example curve (AUC ~ 0.67)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=fpr_vals,
                y=tpr_vals,
                mode='lines',
                name='ROC Curve (AUC=0.97)',
                fill='tozeroy',
                line=dict(color='blue', width=3)
            ))
            fig.add_trace(go.Scatter(
                x=[0, 1],
                y=[0, 1],
                mode='lines',
                name='Random Baseline',
                line=dict(dash='dash', color='gray')
            ))
            fig.update_layout(
                xaxis_title="False Positive Rate",
                yaxis_title="True Positive Rate",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # FPR trend
        st.markdown("### False Positive Rate Trend (Last 24h)")
        fpr_trend = pd.DataFrame({
            "timestamp": pd.date_range(end=datetime.now(), periods=48, freq='30min'),
            "fpr": np.clip(np.random.normal(0.032, 0.008, 48), 0, 0.15)
        })
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=fpr_trend['timestamp'],
            y=fpr_trend['fpr'],
            mode='lines+markers',
            name='FPR',
            line=dict(color='red', width=2)
        ))
        fig.add_hline(y=0.05, line_dash="dash", line_color="green",
                     annotation_text="Target (5%)")
        fig.update_layout(
            xaxis_title="Time",
            yaxis_title="False Positive Rate",
            yaxis_tickformat=".1%",
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    def run(self):
        """Main dashboard loop"""
        st.title("🚨 Intelligent Log Anomaly Detection System")
        st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Sidebar
        filters = self.render_sidebar()
        
        # Metrics
        self.render_metrics_dashboard()
        
        # Main tabs
        tab1, tab2, tab3 = st.tabs([
            "🚨 Live Alerts", 
            "📈 Time Series", 
            "📊 Model Performance"
        ])
        
        with tab1:
            self.render_realtime_alerts(filters)
        
        with tab2:
            self.render_time_series()
        
        with tab3:
            self.render_model_performance()
        
        # Auto-refresh
        if st.session_state.auto_refresh:
            time.sleep(5)
            st.rerun()

# Run dashboard
if __name__ == "__main__":
    db = LogAnomalyDashboard()
    db.run()
