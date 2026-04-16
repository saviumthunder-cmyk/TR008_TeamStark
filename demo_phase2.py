import os
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Feature Engineering Explorer", layout="wide")

st.title("Phase 2: Feature Engineering Explorer")

@st.cache_data
def load_data():
    if os.path.exists('phase2_features.h5'):
        return pd.read_hdf('phase2_features.h5', 'features')
    return None

features = load_data()

if features is None:
    st.warning("No feature data found. Please run `python verify_phase2.py` first to generate `phase2_features.h5`.")
else:
    st.write("### Feature DataFrame")
    st.dataframe(features.head(100))
    
    st.write("### Feature Statistics")
    st.write(features.describe())
    
    st.write("### Feature Selection")
    selected_feature = st.selectbox("Select a feature to visualize", features.columns)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("#### Feature Distribution")
        fig_hist = px.histogram(features, x=selected_feature, marginal="box")
        st.plotly_chart(fig_hist, use_container_width=True)
        
    with col2:
        st.write("#### Temporal Evolution")
        # Assume index is ordered by time
        fig_line = px.line(x=features.index, y=features[selected_feature])
        st.plotly_chart(fig_line, use_container_width=True)
        
    st.write("### Feature Correlation Matrix (Sampled)")
    # Sample columns to avoid huge matrices
    sample_cols = features.columns[:20] if len(features.columns) > 20 else features.columns
    corr = features[sample_cols].corr()
    fig_corr = px.imshow(corr, text_auto=False, aspect="auto", color_continuous_scale='RdBu_r')
    st.plotly_chart(fig_corr, use_container_width=True)

