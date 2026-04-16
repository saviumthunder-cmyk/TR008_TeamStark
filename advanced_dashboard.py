import dash
from dash import dcc, html, Input, Output, State
import dash_cytoscape as cyto
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from main_system import LogAnomalyDetector

detector = LogAnomalyDetector()
detector.train([
    "2024-01-15 10:30:45 INFO [System] Server started successfully",
    "2024-01-15 10:32:01 ERROR [Database] Connection timeout after 30 seconds",
    "2024-01-15 10:32:30 CRITICAL [System] Out of memory error detected",
    "2024-01-15 10:34:22 ERROR [Auth] Permission denied for user admin"
])

app = dash.Dash(__name__)
app.title = "NEXUS CORE"

# -------------------------------------------------------------
# GRAPH VISUALIZATION GENERATORS
# -------------------------------------------------------------
def get_3d_scatter(anomalies):
    if not anomalies:
        fig = go.Figure()
        fig.update_layout(template="plotly_dark", plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        return fig
    
    df = pd.DataFrame(anomalies)
    df['x'] = np.random.rand(len(df))
    df['y'] = np.random.rand(len(df))
    df['z'] = df['anomaly_score'] / 100.0

    fig = px.scatter_3d(df, x='x', y='y', z='z',
                        color='severity',
                        color_discrete_map={'CRITICAL': '#FF007A', 'HIGH': '#FF4C9D', 'MEDIUM': '#00F0FF', 'LOW': '#A0A5C0'},
                        hover_data=['component', 'anomaly_type'],
                        size='anomaly_score',
                        opacity=0.9)
    
    fig.update_layout(
        margin=dict(l=0, r=0, b=0, t=0),
        template="plotly_dark",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        scene=dict(
            xaxis=dict(showbackground=False, showgrid=False, zeroline=False),
            yaxis=dict(showbackground=False, showgrid=False, zeroline=False),
            zaxis=dict(showbackground=False, showgrid=True, gridcolor='rgba(255, 255, 255, 0.1)', title="")
        )
    )
    return fig

def get_cytoscape_elements(anomalies):
    nodes = [{'data': {'id': 'api_gateway', 'label': 'API Gateway', 'classes': 'root'}}]
    edges = []
    components = set([a['component'] for a in anomalies if a['component']])
    
    for comp in components:
        if comp:
            nodes.append({'data': {'id': comp.lower(), 'label': comp}})
            edges.append({'data': {'source': 'api_gateway', 'target': comp.lower()}})
            
    for a in anomalies:
        if a['severity'] == 'CRITICAL' and a['component']:
            for n in nodes:
                if n['data']['id'] == a['component'].lower():
                    n['classes'] = 'critical'
                    
    return nodes + edges

# -------------------------------------------------------------
# DASHBOARD LAYOUT
# -------------------------------------------------------------
app.layout = html.Div(className="custom-container", children=[
    
    # HEADER
    html.Div([
        html.Marquee("NEXUS CORE - AUTONOMOUS AI SYSTEM", className="header-title"),
        html.Div("Autonomous Detection & Remediation Engine", className="header-subtitle")
    ], style={"textAlign": "center"}),
    
    # TOP SECTION: LOG INPUT (Full Width)
    html.Div(className="premium-card", children=[
        html.Div([
            html.Div("SELF HEALING USING AI TOOLS", className="section-title", style={"color": "#FF007A"}),
            dcc.Textarea(
                id='log-input',
                className='glow-input',
                placeholder='Awaiting telemetry data stream... \nPaste raw logs to execute active analysis cycle.',
                rows=5
            ),
            html.Div([
                html.Button("Analyze Stream", id='analyze-btn', className="action-btn"),
                html.Button("Inject Sample Anomaly", id='sample-btn', className="secondary-btn"),
            ], style={"marginTop": "20px", "textAlign": "right"})
        ])
    ]),
    
    # BOTTOM SECTION: 2-COLUMN SPLIT
    html.Div(style={"display": "flex", "gap": "30px", "flexWrap": "wrap"}, children=[
        
        # LEFT COLUMN (70% Width) - Detection & Analytics
        html.Div(style={"flex": "7", "minWidth": "600px"}, children=[
            html.Div(className="premium-card", children=[
                html.Div("DETECTION ANALYTICS", className="section-title", style={"color": "#00F0FF"}),
                
                # Stats Grid
                html.Div(className="neo-stat-container", children=[
                    html.Div(className="neo-stat", children=[
                        html.Div("0", id="stat-total", className="neo-stat-val", style={"color": "#FFFFFF"}),
                        html.Div("Logs Analyzed", className="neo-stat-label")
                    ]),
                    html.Div(className="neo-stat", children=[
                        html.Div("0", id="stat-critical", className="neo-stat-val", style={"color": "#FF007A"}),
                        html.Div("Critical Outliers", className="neo-stat-label")
                    ]),
                    html.Div(className="neo-stat", children=[
                        html.Div("99.9%", id="stat-health", className="neo-stat-val", style={"color": "#00F0FF"}),
                        html.Div("System Health", className="neo-stat-label")
                    ])
                ]),
                
                html.Hr(style={"borderColor": "rgba(255,255,255,0.05)", "margin": "30px 0"}),
                
                # 3D Mapping graph
                html.Div("Multi-Dimensional Clustering", className="section-title"),
                dcc.Graph(id='3d-scatter', style={"height": "350px"}, config={'displayModeBar': False}),
                
                html.Hr(style={"borderColor": "rgba(255,255,255,0.05)", "margin": "30px 0"}),
                
                # Cytoscape graph
                html.Div("Root Cause Dependency Trace", className="section-title"),
                cyto.Cytoscape(
                    id='cytoscape-graph',
                    elements=get_cytoscape_elements([]),
                    style={'width': '100%', 'height': '300px', 'background': 'rgba(0,0,0,0.2)', 'borderRadius': '12px'},
                    layout={'name': 'breadthfirst', 'directed': True},
                    stylesheet=[
                        {'selector': 'node', 'style': {'label': 'data(label)', 'color': '#fff', 'background-color': '#00F0FF', 'text-halign': 'center', 'text-valign': 'center', 'font-size': '14px', 'font-family': 'Inter'}},
                        {'selector': 'edge', 'style': {'line-color': 'rgba(0, 240, 255, 0.2)', 'target-arrow-color': 'rgba(0, 240, 255, 0.4)', 'target-arrow-shape': 'triangle', 'curve-style': 'bezier'}},
                        {'selector': '.root', 'style': {'background-color': '#FF007A', 'width': 60, 'height': 60}},
                        {'selector': '.critical', 'style': {'background-color': '#FF007A', 'border-width': 4, 'border-color': '#FFF', 'shadow-blur': 25, 'shadow-color': '#FF007A', 'shadow-opacity': 1}}
                    ]
                )
            ])
        ]),
        
        # RIGHT COLUMN (30% Width) - Healing Section
        html.Div(style={"flex": "3", "minWidth": "350px"}, children=[
            html.Div(className="premium-card", style={"height": "calc(100% - 30px)"}, children=[
                html.Div("HEALING ENGINE", className="section-title"),
                html.Div("Live Remediation Sequences:", style={"color": "var(--text-muted)", "marginBottom": "20px", "fontSize": "0.9rem"}),
                
                html.Div(className="healing-console-wrapper", children=[
                    html.Div(id="healing-log", className="healing-console", children=[
                        html.Div(">> ACTIVE. Standing by for telemetry stream...", style={"color": "rgba(0, 240, 255, 0.5)"})
                    ])
                ])
            ])
        ])
    ])
])

# -------------------------------------------------------------
# CALLBACKS
# -------------------------------------------------------------
@app.callback(
    [Output('stat-total', 'children'),
     Output('stat-critical', 'children'),
     Output('stat-health', 'children'),
     Output('stat-health', 'style'),
     Output('healing-log', 'children'),
     Output('3d-scatter', 'figure'),
     Output('cytoscape-graph', 'elements'),
     Output('log-input', 'value')],
    [Input('analyze-btn', 'n_clicks'),
     Input('sample-btn', 'n_clicks')],
    [State('log-input', 'value')]
)
def update_dashboard(analyze_clicks, sample_clicks, current_logs):
    ctx = dash.callback_context
    trigger = ctx.triggered[0]['prop_id'].split('.')[0] if ctx.triggered else None

    if trigger == 'sample-btn':
        sample = (
            "2024-01-16 08:00:00 INFO [API_Gateway] Routing traffic normally\n"
            "2024-01-16 08:05:12 WARNING [Cache] Redis memory at 80%\n"
            "2024-01-16 08:07:44 ERROR [Database] Connection pool exhausted timeout\n"
            "2024-01-16 08:08:12 CRITICAL [Database] Out of memory killer invoked on postgres\n"
            "2024-01-16 08:10:00 ERROR [Auth] Token verification latency > 2000ms"
        )
        return dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update, sample

    if trigger == 'analyze-btn' and current_logs:
        logs = [l for l in current_logs.split('\n') if l.strip()]
        anomalies = detector.detect_anomalies(logs)
        
        total = len(anomalies)
        critical = sum(1 for a in anomalies if a['severity'] == 'CRITICAL')
        health = 100.0 - (critical * 15) - (total * 2)
        health = max(0, health)
        
        health_color = {"color": "#00F0FF"} if health > 80 else {"color": "#FFC107"} if health > 40 else {"color": "#FF007A"}
        
        healing_actions = []
        for a in anomalies:
            if a['severity'] in ['CRITICAL', 'HIGH']:
                healing_actions.append(
                    html.Div(className="log-entry", children=[
                        html.Span(f"[{a['timestamp']}] ", className="timestamp"),
                        html.Span("EXECUTING: ", style={"color": "#FF007A"}),
                        html.Span(f"{a['healing_action']} ", className="action-target"),
                        html.Span(f"-> TARGET: {a['component']}")
                    ])
                )
                
        if not healing_actions:
            healing_actions = [html.Div(">> No critical actions required. System operating normally.", style={"color": "rgba(0, 240, 255, 0.5)"})]
            
        fig_3d = get_3d_scatter(anomalies)
        network = get_cytoscape_elements(anomalies)
        
        return str(total), str(critical), f"{health:.1f}%", health_color, healing_actions, fig_3d, network, dash.no_update
        
    # Default State
    default_log = html.Div(">> ACTIVE. Standing by for telemetry stream...", style={"color": "rgba(0, 240, 255, 0.5)"})
    return "0", "0", "99.9%", {"color": "#00F0FF"}, default_log, get_3d_scatter([]), get_cytoscape_elements([]), dash.no_update

if __name__ == '__main__':
    app.run(debug=True, port=8050)
