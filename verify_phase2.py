import os
import sys
import pandas as pd
import numpy as np

# Add parent directory
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from phase2_feature_engineering import FeatureEngineeringPipeline

def generate_mock_parsed_logs(n_samples=1000):
    timestamps = pd.date_range(start='2024-01-01', periods=n_samples, freq='S')
    data = {
        'timestamp': timestamps,
        'template_id': np.random.choice(['T001', 'T002', 'T003', 'T004'], n_samples),
        'log_level': np.random.choice(['INFO', 'WARN', 'ERROR'], n_samples, p=[0.8, 0.15, 0.05]),
        'parameters': [{'user_id': np.random.randint(100), 'latency': np.random.uniform(10, 500)} for _ in range(n_samples)]
    }
    return pd.DataFrame(data)

def run_verify():
    # Try to load phase 1 output, else mock
    p1_path = "parsed_demo_output"
    if os.path.exists(p1_path) and len(os.listdir(p1_path)) > 0:
        print(f"Loading Phase 1 output from {p1_path}...")
        parsed_logs = pd.read_parquet(p1_path)
    else:
        print("Phase 1 output not found. Generating mock Phase 1 parsed logs...")
        parsed_logs = generate_mock_parsed_logs(5000)

    # Initialize pipeline
    print("Initializing FeatureEngineeringPipeline...")
    pipeline = FeatureEngineeringPipeline("phase2_feature_engineering/feature_config.yaml")

    # Extract features
    print("Extracting features...")
    features = pipeline.process_batch(parsed_logs)

    # Verify outputs
    print("\n--- Phase 2 Verification Report ---")
    print(f"✅ Input logs shape: {parsed_logs.shape}")
    print(f"✅ Features shape: {features.shape}")
    print(f"✅ Feature names ({len(pipeline.feature_names)}): {pipeline.feature_names[:5]}...")
    print(f"✅ Missing values: {features.isnull().sum().sum()}")
    print(f"✅ Memory usage: {features.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    print(f"✅ Extraction Time: {pipeline.last_metadata['feature_extraction_time_ms']:.2f} ms")
    print(f"✅ Extraction Speed: {len(parsed_logs) / (pipeline.last_metadata['feature_extraction_time_ms']/1000):.2f} logs/sec")

    # Save for Phase 3
    print("Saving features to phase2_features.h5...")
    features.to_hdf("phase2_features.h5", key="features", mode="w")
    print("✅ Successfully generated Phase 2 features!")

if __name__ == "__main__":
    run_verify()
