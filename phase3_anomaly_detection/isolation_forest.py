import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

class IsolationForestDetector:
    def __init__(self, config):
        self.config = config.get("models", {}).get("isolation_forest", {})
        self.enabled = self.config.get("enabled", True)
        
        self.model = IsolationForest(
            n_estimators=self.config.get("n_estimators", 200),
            contamination=self.config.get("contamination", 0.1),
            bootstrap=self.config.get("bootstrap", True),
            random_state=self.config.get("random_state", 42)
        )
        
    def fit(self, X: pd.DataFrame):
        if not self.enabled or X.empty:
            return self
        
        # Ensure only numeric data
        X_num = X.select_dtypes(include=[np.number]).fillna(0)
        self.model.fit(X_num)
        return self
        
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if not self.enabled or X.empty:
            return np.zeros(len(X))
            
        X_num = X.select_dtypes(include=[np.number]).fillna(0)
        
        # IF returns -1 for anomaly, 1 for normal
        # We convert to a 0-1 anomaly score
        scores = self.model.decision_function(X_num)
        
        # Normalize roughly to 0-1 range where 1 is highly anomalous (lower dec fun)
        # Using a simple min-max scaling equivalent based on empirical bounds
        # For a standard mapping: anomaly score = 0.5 - decision_function
        anomaly_scores = 0.5 - scores
        # Clip
        anomaly_scores = np.clip(anomaly_scores, 0, 1)
        
        return anomaly_scores
