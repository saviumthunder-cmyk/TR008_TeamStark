import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from phase3_anomaly_detection import EnsembleDetector

st.set_page_config(page_title="Phase 3: Live Detection Demo", layout="wide")

st.title("Phase 3: Live Anomaly Detection Dashboard")

@st.cache_resource
def load_model_and_data():
    features_path = "phase2_features.h5"
    if os.path.exists(features_path):
        features = pd.read_hdf(features_path, key="features")
    else:
        # Generate mock features
        features = pd.DataFrame(np.random.normal(0, 1, size=(500, 20)))
        
    detector = EnsembleDetector(config_path="phase3_anomaly_detection/phase3_config.yaml")
    # Quick fit
    detector.train(features[:400], np.zeros(400)) 
    return detector, features

detector, features = load_model_and_data()

st.sidebar.header("Testing Parameters")
num_samples = st.sidebar.slider("Number of samples to process", 10, 100, 50)
inject_anomaly = st.sidebar.button("Inject Anomaly Now")

# Take a slice to predict
current_batch = features.sample(num_samples).copy()

if inject_anomaly:
    st.sidebar.error("Anomaly Injected!")
    # Corrupt the first few rows
    current_batch.iloc[:5] += 10

st.write("### Processing Live Stream Data...")

predictions = detector.predict(current_batch)
scores = detector.anomaly_scores

# Display metrics
col1, col2, col3 = st.columns(3)
col1.metric("Total Logs Processed", len(current_batch))
col2.metric("Anomalies Detected", int(predictions.sum()))
col3.metric("Max Anomaly Score", round(float(np.max(scores)), 3))

# Display results
results_df = current_batch.copy()
results_df['Anomaly_Score'] = scores
results_df['Is_Anomaly'] = predictions
results_df['Severity'] = detector.scorer.score(scores)

st.write("### Prediction Results")
st.dataframe(results_df[['Anomaly_Score', 'Is_Anomaly', 'Severity']].head(10))

# Plot
st.write("### Anomaly Score Timeline")
fig = px.bar(results_df.reset_index(), y='Anomaly_Score', color='Is_Anomaly',
             color_continuous_scale=['blue', 'red'])
fig.add_hline(y=detector.thresholder.get_threshold(), line_dash="dash", line_color="orange", annotation_text="Threshold")
st.plotly_chart(fig, use_container_width=True)

if predictions.sum() > 0:
    st.write("### Automated Explanation for Top Anomaly")
    anom_idx = np.where(predictions == 1)[0][0]
    explanation = detector.explain(current_batch.iloc[anom_idx])
    
    st.error(f"**Primary Cause:** {explanation['primary_cause']}")
    if explanation['contributing_factors']:
        st.write("**Top Contributing Features:**")
        factors_df = pd.DataFrame(explanation['contributing_factors'])
        st.table(factors_df)
