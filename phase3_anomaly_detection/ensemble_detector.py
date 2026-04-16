import os
import yaml
import time
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

from .isolation_forest import IsolationForestDetector
from .lstm_autoencoder import LSTMAutoencoderDetector
from .xgboost_detector import XGBoostDetector
from .adaptive_threshold import AdaptiveThreshold
from .severity_scorer import SeverityScorer
from .anomaly_explainer import AnomalyExplainer

class EnsembleDetector:
    def __init__(self, config_path="phase3_config.yaml"):
        if isinstance(config_path, str) and os.path.exists(config_path):
            with open(config_path, 'r') as f:
                self.config = yaml.safe_load(f)
        else:
            self.config = config_path if isinstance(config_path, dict) else {}
            
        self.strategy = self.config.get("ensemble", {}).get("strategy", "weighted_average")
        self.weights = self.config.get("ensemble", {}).get("weights", [0.3, 0.4, 0.3])
        
        self.iforest = IsolationForestDetector(self.config)
        self.lstm = LSTMAutoencoderDetector(self.config)
        self.xgb = XGBoostDetector(self.config)
        
        self.thresholder = AdaptiveThreshold(self.config)
        self.scorer = SeverityScorer(self.config)
        self.explainer = AnomalyExplainer(self.config)
        
        self.anomaly_scores = np.array([])
        
    def train(self, features: pd.DataFrame, labels: np.ndarray = None):
        """ Train the ensemble components """
        print("Training Isolation Forest...")
        self.iforest.fit(features)
        
        print("Training LSTM Autoencoder...")
        self.lstm.fit(features)
        
        if labels is not None and len(np.unique(labels)) > 1:
            print("Training XGBoost...")
            self.xgb.fit(features, labels)
            
        # Fit thresholder
        scores = self._compute_ensemble_scores(features)
        self.thresholder.fit(scores)
        
        return self
        
    def _compute_ensemble_scores(self, X: pd.DataFrame) -> np.ndarray:
        s_if = self.iforest.predict(X)
        s_lstm = self.lstm.predict(X)
        s_xgb = self.xgb.predict(X)
        
        w_if, w_lstm, w_xgb = self.weights
        
        if not self.xgb.is_trained:
            # Rebalance weights if XGB not trained
            total = w_if + w_lstm
            w_if, w_lstm = w_if/total, w_lstm/total
            w_xgb = 0.0
            
        final_scores = (s_if * w_if) + (s_lstm * w_lstm) + (s_xgb * w_xgb)
        return final_scores

    def predict(self, features: pd.DataFrame) -> np.ndarray:
        start_time = time.time()
        
        scores = self._compute_ensemble_scores(features)
        self.anomaly_scores = scores
        self.thresholder.update(scores)
        
        threshold = self.thresholder.get_threshold()
        
        labels = (scores > threshold).astype(int)
        
        self.latency_ms = (time.time() - start_time) * 1000
        return labels
        
    def explain(self, feature_row: pd.Series) -> dict:
        return self.explainer.explain(feature_row)

    def save_models(self, path):
        os.makedirs(path, exist_ok=True)
        # Placeholder for actual model saving using standard joblib/keras save methods
        with open(os.path.join(path, "ensemble_meta.txt"), "w") as f:
            f.write("Models trained and optimized")
