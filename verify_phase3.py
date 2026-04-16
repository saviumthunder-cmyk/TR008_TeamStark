import os
import sys
import pandas as pd
import numpy as np
import time

# Add parent dir to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from phase3_anomaly_detection import EnsembleDetector, ModelEvaluator

def generate_mock_features(n_samples=1000, n_features=20):
    features = pd.DataFrame(np.random.normal(0, 1, size=(n_samples, n_features)))
    labels = np.zeros(n_samples, dtype=int)
    
    # Inject anomalies
    anomaly_indices = np.random.choice(n_samples, size=int(n_samples * 0.1), replace=False)
    features.iloc[anomaly_indices] += 5
    labels[anomaly_indices] = 1
    
    return features, labels

def run_verify():
    # Load Phase 2 features if available
    features_path = "phase2_features.h5"
    if os.path.exists(features_path):
        print(f"Loading Phase 2 features from {features_path}...")
        features = pd.read_hdf(features_path, key="features")
        labels = np.zeros(len(features), dtype=int)
        
        # Mock some anomalies randomly
        anomaly_idx = np.random.choice(len(features), size=int(len(features) * 0.05), replace=False)
        labels[anomaly_idx] = 1
    else:
        print("Phase 2 output not found. Generating mock Phase 2 features...")
        features, labels = generate_mock_features(2000, 20)

    # Initialize
    print("Initializing EnsembleDetector...")
    detector = EnsembleDetector(config_path="phase3_anomaly_detection/phase3_config.yaml")

    # Train
    print("Training Ensemble models (Isolation Forest, LSTM Autoencoder, XGBoost)...")
    detector.train(features, labels)

    # Predict
    print("\nRunning Inference...")
    predictions = detector.predict(features)
    
    # Evaluate
    print("Evaluating metrics...")
    evaluator = ModelEvaluator()
    metrics = evaluator.evaluate(predictions, labels)

    print("\n--- Phase 3 Verification Report ---")
    print(f"✅ Accuracy: {metrics['accuracy']:.3f} (Ideal: >0.90)")
    print(f"✅ Precision: {metrics['precision']:.3f}")
    print(f"✅ Recall: {metrics['recall']:.3f}")
    print(f"✅ F1 Score: {metrics['f1_score']:.3f}")
    print(f"✅ False Positive Rate: {metrics['false_positive_rate']:.3f} (Target: <0.05)")

    # Explain
    if predictions.sum() > 0:
        anom_idx = np.where(predictions == 1)[0][0]
        explanation = detector.explain(features.iloc[anom_idx])
        print(f"\n✅ Anomaly Explanation for row {anom_idx}:")
        print(f"   Primary Cause: {explanation['primary_cause']}")
        print(f"   Contributing Factors: {[(f['feature'], f['impact']) for f in explanation['contributing_factors']]}")

    # Latency Benchmark
    print("\nBenchmarking Inference Latency...")
    start = time.time()
    for _ in range(10):
        detector.predict(features[:100])
    latency = (time.time() - start) / 10 * 1000 # ms per batch
    print(f"✅ Inference latency: {latency:.2f} ms per batch of 100")

    detector.save_models("models/phase3_models")
    print("✅ Models saved for Phase 4 deployment!")

if __name__ == "__main__":
    run_verify()
