# main_system.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re
from collections import Counter, defaultdict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
from typing import List, Dict, Any, Tuple
import json
import warnings
warnings.filterwarnings('ignore')

class LogAnomalyDetector:
    """Intelligent Log Anomaly Detection System"""
    
    def __init__(self):
        self.model = IsolationForest(contamination=0.1, random_state=42)
        self.vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
        self.scaler = StandardScaler()
        self.anomaly_patterns = []
        self.historical_stats = {}
        
    def parse_log(self, log_entry: str) -> Dict:
        """Parse structured and unstructured log entries"""
        parsed = {
            'timestamp': None,
            'level': 'INFO',
            'source': 'system',
            'message': log_entry,
            'error_code': None,
            'component': None
        }
        
        # Extract timestamp patterns
        timestamp_patterns = [
            r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})',
            r'(\d{2}/\w+/\d{4}:\d{2}:\d{2}:\d{2})',
            r'\[(\d{2}:\d{2}:\d{2})\]'
        ]
        
        for pattern in timestamp_patterns:
            match = re.search(pattern, log_entry)
            if match:
                parsed['timestamp'] = match.group(1)
                break
        
        # Extract log level
        level_patterns = r'\b(ERROR|WARNING|INFO|DEBUG|CRITICAL|FATAL)\b'
        level_match = re.search(level_patterns, log_entry, re.IGNORECASE)
        if level_match:
            parsed['level'] = level_match.group(1).upper()
        
        # Extract error codes
        error_pattern = r'error\s+code:\s*(\w+)'
        error_match = re.search(error_pattern, log_entry, re.IGNORECASE)
        if error_match:
            parsed['error_code'] = error_match.group(1)
        
        # Extract component names
        component_patterns = [
            r'\[(\w+)\]',
            r'(\w+)(?:\.exe|\/|\\)',
            r'from\s+(\w+)'
        ]
        
        for pattern in component_patterns:
            comp_match = re.search(pattern, log_entry, re.IGNORECASE)
            if comp_match:
                parsed['component'] = comp_match.group(1)
                break
                
        return parsed
    
    def extract_features(self, logs: List[str], is_training: bool = False) -> np.ndarray:
        """Extract features from logs for anomaly detection"""
        parsed_logs = [self.parse_log(log) for log in logs]
        
        # Text features using TF-IDF
        if is_training:
            text_features = self.vectorizer.fit_transform(logs).toarray()
        else:
            text_features = self.vectorizer.transform(logs).toarray()
        
        # Statistical features
        statistical_features = []
        for parsed in parsed_logs:
            features = []
            
            # Log level encoding
            level_encoding = {
                'DEBUG': 0, 'INFO': 1, 'WARNING': 2, 
                'ERROR': 3, 'CRITICAL': 4, 'FATAL': 5
            }
            features.append(level_encoding.get(parsed['level'], 1))
            
            # Message length
            features.append(len(parsed['message']))
            
            # Special character count
            features.append(len(re.findall(r'[!@#$%^&*()_+{}|:<>?]', parsed['message'])))
            
            # Number count
            features.append(len(re.findall(r'\d+', parsed['message'])))
            
            # Word count
            features.append(len(parsed['message'].split()))
            
            statistical_features.append(features)
        
        statistical_features = np.array(statistical_features)
        
        # Combine features
        combined_features = np.hstack([text_features, statistical_features])
        
        if is_training:
            return self.scaler.fit_transform(combined_features)
        else:
            return self.scaler.transform(combined_features)
    
    def train(self, logs: List[str]):
        """Train the anomaly detection model"""
        features = self.extract_features(logs, is_training=True)
        self.model.fit(features)
        
        # Calculate historical statistics
        self.historical_stats = {
            'avg_log_length': np.mean([len(log) for log in logs]),
            'std_log_length': np.std([len(log) for log in logs]),
            'common_errors': self._extract_common_errors(logs),
            'error_rate': logs.count('ERROR') / len(logs) if logs else 0
        }
        
    def detect_anomalies(self, logs: List[str]) -> List[Dict]:
        """Detect anomalies in log entries"""
        features = self.extract_features(logs, is_training=False)
        predictions = self.model.predict(features)
        scores = self.model.score_samples(features)
        
        anomalies = []
        for i, (log, pred, score) in enumerate(zip(logs, predictions, scores)):
            parsed = self.parse_log(log)
            
            # Calculate anomaly score (0-100)
            anomaly_score = abs(score) * 20 if score < 0 else 0
            anomaly_score = min(100, anomaly_score)
            
            is_anomaly = pred == -1
            
            if is_anomaly:
                # Determine anomaly type
                anomaly_type = self._classify_anomaly(parsed, log)
                
                # Suggest healing action
                healing_action = self._suggest_healing(anomaly_type, parsed)
                
                anomalies.append({
                    'log_index': i,
                    'timestamp': parsed['timestamp'],
                    'log_message': log,
                    'log_level': parsed['level'],
                    'component': parsed['component'],
                    'error_code': parsed['error_code'],
                    'anomaly_score': round(anomaly_score, 2),
                    'anomaly_type': anomaly_type,
                    'severity': self._calculate_severity(anomaly_score, parsed['level']),
                    'healing_action': healing_action,
                    'is_anomaly': True
                })
        
        return anomalies
    
    def _classify_anomaly(self, parsed: Dict, log: str) -> str:
        """Classify the type of anomaly"""
        if parsed['level'] in ['ERROR', 'CRITICAL', 'FATAL']:
            if 'timeout' in log.lower():
                return 'Temporal Latency Outlier'
            elif 'memory' in log.lower() or 'out of memory' in log.lower():
                return 'Resource Saturation Point'
            elif 'connection' in log.lower() or 'failed to connect' in log.lower():
                return 'Network Topology Severance'
            elif 'permission' in log.lower() or 'access denied' in log.lower():
                return 'Authorization Vector Violation'
            else:
                return 'Stochastic Error Cluster'
        elif parsed['level'] == 'WARNING':
            return 'Sub-critical Statistical Degradation'
        else:
            return 'Behavioral Baseline Deviation'
    
    def _suggest_healing(self, anomaly_type: str, parsed: Dict) -> str:
        """Suggest self-healing actions based on anomaly type"""
        healing_actions = {
            'Temporal Latency Outlier': 'Increase timeout threshold or optimize query performance',
            'Resource Saturation Point': 'Trigger garbage collection and restart affected service',
            'Network Topology Severance': 'Retry connection with exponential backoff',
            'Authorization Vector Violation': 'Reset access tokens and verify permissions',
            'Stochastic Error Cluster': 'Execute error recovery protocol and alert admin',
            'Sub-critical Statistical Degradation': 'Monitor closely, prepare failover if needed',
            'Behavioral Baseline Deviation': 'Update baseline model and investigate root cause'
        }
        return healing_actions.get(anomaly_type, 'Investigate and apply standard recovery procedure')
    
    def _calculate_severity(self, anomaly_score: float, log_level: str) -> str:
        """Calculate severity level"""
        if anomaly_score > 80 or log_level in ['CRITICAL', 'FATAL']:
            return 'CRITICAL'
        elif anomaly_score > 60 or log_level == 'ERROR':
            return 'HIGH'
        elif anomaly_score > 40 or log_level == 'WARNING':
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def _extract_common_errors(self, logs: List[str]) -> List[str]:
        """Extract common error patterns from logs"""
        error_logs = [log for log in logs if 'error' in log.lower()]
        if not error_logs:
            return []
        
        # Extract common phrases
        words = []
        for log in error_logs:
            words.extend(log.lower().split())
        
        common_words = Counter(words).most_common(10)
        return [word for word, count in common_words if len(word) > 3]
    
    def generate_report(self, anomalies: List[Dict]) -> Dict:
        """Generate comprehensive anomaly report"""
        if not anomalies:
            return {'status': 'healthy', 'message': 'No anomalies detected'}
        
        severity_counts = Counter([a['severity'] for a in anomalies])
        anomaly_types = Counter([a['anomaly_type'] for a in anomalies])
        
        return {
            'status': 'anomaly_detected',
            'total_anomalies': len(anomalies),
            'severity_distribution': dict(severity_counts),
            'anomaly_types': dict(anomaly_types),
            'critical_anomalies': [a for a in anomalies if a['severity'] == 'CRITICAL'],
            'healing_suggestions': list(set([a['healing_action'] for a in anomalies])),
            'affected_components': list(set([a['component'] for a in anomalies if a['component']])),
            'timestamp': datetime.now().isoformat()
        }

# Dashboard Application
class AnomalyDashboard:
    """Interactive Dashboard for Log Anomaly Detection"""
    
    def __init__(self, detector: LogAnomalyDetector):
        self.detector = detector
        self.anomaly_history = []
        self.app = dash.Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])
        self.setup_layout()
        self.setup_callbacks()
    
    def setup_layout(self):
        """Setup dashboard layout"""
        self.app.layout = dbc.Container([
            dbc.Row([
                dbc.Col(html.H1("🔍 Intelligent Log Anomaly & Self-Healing Detection System", 
                               className="text-center text-primary mb-4"), width=12)
            ]),
            
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("📝 Log Input"),
                        dbc.CardBody([
                            dcc.Textarea(
                                id='log-input',
                                placeholder='Paste your system logs here...\nExample:\n2024-01-15 10:30:45 ERROR [Database] Connection timeout after 30s\n2024-01-15 10:31:12 WARNING [Memory] High memory usage detected\n2024-01-15 10:32:01 INFO [System] Normal operation',
                                style={'width': '100%', 'height': '200px'},
                                className='mb-3'
                            ),
                            html.Div([
                                dbc.Button("🔍 Detect Anomalies", id='detect-btn', 
                                         color="primary", className="mr-2"),
                                dbc.Button("🧹 Clear", id='clear-btn', 
                                         color="secondary", className="mr-2"),
                                dbc.Button("📊 Load Sample", id='sample-btn', 
                                         color="info"),
                            ], className='text-center')
                        ])
                    ])
                ], width=6),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("📊 Anomaly Summary"),
                        dbc.CardBody([
                            html.Div(id='summary-stats'),
                            dcc.Graph(id='severity-chart')
                        ])
                    ])
                ], width=6)
            ], className='mb-4'),
            
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("🚨 Detected Anomalies"),
                        dbc.CardBody([
                            html.Div(id='anomaly-table'),
                            html.Div(id='healing-suggestions', className='mt-3')
                        ])
                    ])
                ], width=12)
            ], className='mb-4'),
            
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("📈 Real-time Monitoring"),
                        dbc.CardBody([
                            dcc.Graph(id='anomaly-timeline'),
                            dcc.Interval(
                                id='interval-component',
                                interval=5*1000,  # Update every 5 seconds
                                n_intervals=0
                            )
                        ])
                    ])
                ], width=12)
            ])
        ], fluid=True, className='mt-3')
    
    def setup_callbacks(self):
        """Setup dashboard callbacks"""
        
        @self.app.callback(
            [Output('summary-stats', 'children'),
             Output('severity-chart', 'figure'),
             Output('anomaly-table', 'children'),
             Output('healing-suggestions', 'children'),
             Output('anomaly-timeline', 'figure')],
            [Input('detect-btn', 'n_clicks'),
             Input('clear-btn', 'n_clicks'),
             Input('sample-btn', 'n_clicks'),
             Input('interval-component', 'n_intervals')],
            [State('log-input', 'value')]
        )
        def update_dashboard(detect_clicks, clear_clicks, sample_clicks, interval, input_value):
            ctx = dash.callback_context
            
            if not ctx.triggered:
                return self.get_empty_state()
            
            trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
            
            if trigger_id == 'clear-btn':
                return self.get_empty_state()
            
            elif trigger_id == 'sample-btn':
                sample_logs = self.get_sample_logs()
                return self.process_logs(sample_logs)
            
            elif trigger_id == 'detect-btn' and input_value:
                logs = input_value.strip().split('\n')
                return self.process_logs(logs)
            
            elif trigger_id == 'interval-component' and self.anomaly_history:
                return self.process_logs([], use_history=True)
            
            return self.get_empty_state()
    
    def process_logs(self, logs: List[str], use_history: bool = False):
        """Process logs and detect anomalies"""
        if use_history and self.anomaly_history:
            # Use historical data for monitoring
            recent_anomalies = self.anomaly_history[-10:]
            summary = self.generate_summary_stats(recent_anomalies)
            severity_fig = self.create_severity_chart(recent_anomalies)
            table = self.create_anomaly_table(recent_anomalies)
            healing = self.create_healing_suggestions(recent_anomalies)
            timeline = self.create_timeline_chart(recent_anomalies)
            return summary, severity_fig, table, healing, timeline
        
        if not logs or logs == ['']:
            return self.get_empty_state()
        
        # Remove empty lines
        logs = [log for log in logs if log.strip()]
        
        if not logs:
            return self.get_empty_state()
        
        # Train detector if not trained
        if not hasattr(self.detector, 'model') or not self.detector.model:
            self.detector.train(logs)
        
        # Detect anomalies
        anomalies = self.detector.detect_anomalies(logs)
        self.anomaly_history.extend(anomalies)
        
        # Keep only last 100 anomalies
        if len(self.anomaly_history) > 100:
            self.anomaly_history = self.anomaly_history[-100:]
        
        # Generate report
        report = self.detector.generate_report(anomalies)
        
        # Create dashboard components
        summary = self.generate_summary_stats(anomalies, report)
        severity_fig = self.create_severity_chart(anomalies)
        table = self.create_anomaly_table(anomalies)
        healing = self.create_healing_suggestions(anomalies)
        timeline = self.create_timeline_chart(anomalies)
        
        return summary, severity_fig, table, healing, timeline
    
    def generate_summary_stats(self, anomalies: List[Dict], report: Dict = None):
        """Generate summary statistics HTML"""
        if not anomalies:
            return html.Div([
                html.H4("✅ System Status: Healthy", className="text-success"),
                html.P("No anomalies detected in current logs")
            ])
        
        total = len(anomalies)
        critical = len([a for a in anomalies if a['severity'] == 'CRITICAL'])
        high = len([a for a in anomalies if a['severity'] == 'HIGH'])
        medium = len([a for a in anomalies if a['severity'] == 'MEDIUM'])
        low = len([a for a in anomalies if a['severity'] == 'LOW'])
        
        return html.Div([
            html.H4(f"🚨 Anomaly Detection Summary", className="text-warning"),
            html.Hr(),
            html.Div([
                html.Div([
                    html.H5(f"{total}", className="text-center"),
                    html.P("Total Anomalies", className="text-center text-muted")
                ], className="col-3"),
                html.Div([
                    html.H5(f"{critical}", className="text-center text-danger"),
                    html.P("Critical", className="text-center text-muted")
                ], className="col-3"),
                html.Div([
                    html.H5(f"{high}", className="text-center text-warning"),
                    html.P("High", className="text-center text-muted")
                ], className="col-3"),
                html.Div([
                    html.H5(f"{medium}", className="text-center text-info"),
                    html.P("Medium", className="text-center text-muted")
                ], className="col-3"),
            ], className="row"),
            html.Br(),
            html.Div([
                html.P(f"🔧 Suggested Actions: {len(set([a['healing_action'] for a in anomalies]))} unique recovery procedures"),
                html.P(f"🎯 Affected Components: {len(set([a['component'] for a in anomalies if a['component']]))}"),
            ])
        ])
    
    def create_severity_chart(self, anomalies: List[Dict]):
        """Create severity distribution chart"""
        if not anomalies:
            fig = go.Figure()
            fig.add_annotation(text="No anomalies detected", x=0.5, y=0.5, showarrow=False)
            fig.update_layout(template="plotly_dark", height=300)
            return fig
        
        severity_counts = Counter([a['severity'] for a in anomalies])
        
        fig = go.Figure(data=[
            go.Bar(
                x=list(severity_counts.keys()),
                y=list(severity_counts.values()),
                marker_color=['#ff4444', '#ff8800', '#ffcc00', '#44ff44'],
                text=list(severity_counts.values()),
                textposition='auto'
            )
        ])
        
        fig.update_layout(
            title="Anomalies by Severity",
            xaxis_title="Severity Level",
            yaxis_title="Count",
            template="plotly_dark",
            height=300,
            showlegend=False
        )
        
        return fig
    
    def create_anomaly_table(self, anomalies: List[Dict]):
        """Create anomaly table HTML"""
        if not anomalies:
            return html.Div("No anomalies detected", className="text-muted text-center")
        
        table_rows = []
        for anomaly in anomalies[:10]:  # Show only top 10
            severity_color = {
                'CRITICAL': 'danger',
                'HIGH': 'warning',
                'MEDIUM': 'info',
                'LOW': 'secondary'
            }.get(anomaly['severity'], 'secondary')
            
            table_rows.append(
                html.Tr([
                    html.Td(anomaly.get('timestamp', 'N/A'), style={'font-size': '12px'}),
                    html.Td(html.Span(anomaly['severity'], className=f"badge bg-{severity_color}")),
                    html.Td(anomaly['anomaly_type'].replace('_', ' ').title(), style={'font-size': '12px'}),
                    html.Td(f"{anomaly['anomaly_score']:.1f}", style={'font-size': '12px'}),
                    html.Td(anomaly['log_message'][:50] + "...", style={'font-size': '12px'})
                ])
            )
        
        return html.Div([
            html.H5("Recent Anomalies"),
            html.Div(style={'max-height': '400px', 'overflow-y': 'auto'}, children=[
                dbc.Table([
                    html.Thead(html.Tr([
                        html.Th("Timestamp"), html.Th("Severity"), 
                        html.Th("Type"), html.Th("Score"), html.Th("Message")
                    ])),
                    html.Tbody(table_rows)
                ], bordered=True, dark=True, striped=True, hover=True, size='sm')
            ])
        ])
    
    def create_healing_suggestions(self, anomalies: List[Dict]):
        """Create healing suggestions"""
        if not anomalies:
            return html.Div()
        
        unique_actions = {}
        for anomaly in anomalies:
            if anomaly['healing_action'] not in unique_actions:
                unique_actions[anomaly['healing_action']] = anomaly['severity']
        
        suggestions = []
        for action, severity in unique_actions.items():
            severity_icon = {
                'CRITICAL': '🔴',
                'HIGH': '🟠',
                'MEDIUM': '🟡',
                'LOW': '🟢'
            }.get(severity, '⚪')
            
            suggestions.append(
                dbc.Alert(
                    f"{severity_icon} {action}",
                    color="info" if severity != 'CRITICAL' else "danger",
                    className="mb-2"
                )
            )
        
        return html.Div([
            html.H5("🤖 Self-Healing Recommendations"),
            html.Div(suggestions)
        ])
    
    def create_timeline_chart(self, anomalies: List[Dict]):
        """Create anomaly timeline chart"""
        if not anomalies:
            fig = go.Figure()
            fig.add_annotation(text="No anomalies to display", x=0.5, y=0.5, showarrow=False)
            fig.update_layout(template="plotly_dark", height=300)
            return fig
        
        # Create timeline data
        timestamps = [a.get('timestamp', f"Anomaly {i}") for i, a in enumerate(anomalies)]
        scores = [a['anomaly_score'] for a in anomalies]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=list(range(len(anomalies))),
            y=scores,
            mode='lines+markers',
            name='Anomaly Score',
            line=dict(color='red', width=2),
            marker=dict(size=8, color=scores, colorscale='Viridis', showscale=True)
        ))
        
        fig.update_layout(
            title="Anomaly Detection Timeline",
            xaxis_title="Anomaly Index",
            yaxis_title="Anomaly Score (0-100)",
            template="plotly_dark",
            height=300,
            hovermode='closest'
        )
        
        # Add threshold line
        fig.add_hline(y=50, line_dash="dash", line_color="orange", 
                      annotation_text="Warning Threshold")
        fig.add_hline(y=75, line_dash="dash", line_color="red",
                      annotation_text="Critical Threshold")
        
        return fig
    
    def get_empty_state(self):
        """Return empty dashboard state"""
        empty_fig = go.Figure()
        empty_fig.add_annotation(text="No data loaded", x=0.5, y=0.5, showarrow=False)
        empty_fig.update_layout(template="plotly_dark", height=300)
        
        return (
            html.Div("Click 'Load Sample' or paste logs to begin analysis"),
            empty_fig,
            html.Div("No anomalies detected"),
            html.Div(),
            empty_fig
        )
    
    def get_sample_logs(self) -> List[str]:
        """Get sample log data for demonstration"""
        return [
            "2024-01-15 10:30:45 INFO [System] Server started successfully",
            "2024-01-15 10:31:12 INFO [Database] Connection pool initialized",
            "2024-01-15 10:32:01 ERROR [Database] Connection timeout after 30 seconds",
            "2024-01-15 10:32:15 WARNING [Memory] Memory usage at 95%",
            "2024-01-15 10:32:30 CRITICAL [System] Out of memory error detected",
            "2024-01-15 10:33:00 INFO [Network] Normal traffic flow",
            "2024-01-15 10:34:22 ERROR [Auth] Permission denied for user admin",
            "2024-01-15 10:35:10 INFO [System] Garbage collection triggered",
            "2024-01-15 10:36:45 ERROR [Database] Failed to connect to replica",
            "2024-01-15 10:37:30 WARNING [Cache] Cache miss ratio high",
            "2024-01-15 10:38:15 INFO [API] Request processed successfully",
            "2024-01-15 10:39:00 ERROR [Storage] Disk space critically low",
        ]
    
    def run(self, port=8050):
        """Run the dashboard"""
        self.app.run(debug=True, port=port)

# Evaluation Metrics
class SystemEvaluator:
    """Evaluate the anomaly detection system"""
    
    def __init__(self, detector: LogAnomalyDetector):
        self.detector = detector
        self.results = []
    
    def evaluate(self, test_logs: List[str], ground_truth: List[bool]) -> Dict:
        """Evaluate detection accuracy"""
        anomalies = self.detector.detect_anomalies(test_logs)
        predicted = [False] * len(test_logs)
        
        for anomaly in anomalies:
            predicted[anomaly['log_index']] = True
        
        # Calculate metrics
        tp = sum(1 for p, g in zip(predicted, ground_truth) if p and g)
        tn = sum(1 for p, g in zip(predicted, ground_truth) if not p and not g)
        fp = sum(1 for p, g in zip(predicted, ground_truth) if p and not g)
        fn = sum(1 for p, g in zip(predicted, ground_truth) if not p and g)
        
        accuracy = (tp + tn) / len(test_logs) if len(test_logs) > 0 else 0
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        false_positive_rate = fp / (fp + tn) if (fp + tn) > 0 else 0
        
        metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1_score,
            'false_positive_rate': false_positive_rate,
            'true_positives': tp,
            'false_positives': fp,
            'true_negatives': tn,
            'false_negatives': fn
        }
        
        self.results.append(metrics)
        return metrics
    
    def generate_evaluation_report(self) -> pd.DataFrame:
        """Generate comprehensive evaluation report"""
        if not self.results:
            return pd.DataFrame()
        
        df = pd.DataFrame(self.results)
        summary = df.describe()
        
        print("\n" + "="*50)
        print("SYSTEM EVALUATION REPORT")
        print("="*50)
        print(f"\nAverage Accuracy: {df['accuracy'].mean():.2%}")
        print(f"Average Precision: {df['precision'].mean():.2%}")
        print(f"Average Recall: {df['recall'].mean():.2%}")
        print(f"Average F1-Score: {df['f1_score'].mean():.2%}")
        print(f"Average False Positive Rate: {df['false_positive_rate'].mean():.2%}")
        print("\n" + "="*50)
        
        return summary

# Main execution
def main():
    """Main function to run the system"""
    print("Initializing Intelligent Log Anomaly Detection System...")
    
    # Initialize detector
    detector = LogAnomalyDetector()
    
    # Train with sample data
    sample_logs = [
        "2024-01-15 10:30:45 INFO System normal operation",
        "2024-01-15 10:31:12 WARNING High latency detected",
        "2024-01-15 10:32:01 ERROR Database connection failed",
        "2024-01-15 10:33:30 INFO System recovery initiated",
    ]
    detector.train(sample_logs)
    
    # Initialize dashboard
    dashboard = AnomalyDashboard(detector)
    
    # Initialize evaluator
    evaluator = SystemEvaluator(detector)
    
    print("\nSystem Ready!")
    print("Dashboard will be available at: http://localhost:8050")
    print("\nEvaluation Metrics Tracked:")
    print("   - Detection Accuracy")
    print("   - False Positive Rate")
    print("   - Precision, Recall, F1-Score")
    
    # Run dashboard
    dashboard.run()

if __name__ == "__main__":
    main()
