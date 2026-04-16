# Phase 4: Anomaly Alerts Dashboard

This forms the unified interaction layer (Level 4) of the Log Anomaly Detection System built in Streamlit.
It reads the `h5`/`parquet` outputs seamlessly or streams websockets from Phase 3 algorithms and visualizes SHAP explanations, Timeline series, thresholds, and false-positive tracking feedback loops.

## Deployment Instructions

### Local Run 
Make sure you have installed Phase 4 dependencies:
```bash
pip install -r requirements.txt
```

Run the dashboard:
```bash
streamlit run app.py
```

### Docker
To bundle it for the hackathon presentation or remote host:
```bash
docker build -t log-dashboard .
docker run -p 8501:8501 log-dashboard
```

## Features
- **Real-time Alert Feed**: Stream anomalies and acknowledge them
- **Explainability**: SHAP value waterfall charts integration
- **Time Series**: Volume vs Threshold metrics
- **Feedback Loops**: Collect false positive responses to automatically fine-tune models in Phase 3.
