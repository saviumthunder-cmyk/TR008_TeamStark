import numpy as np

class SeverityScorer:
    def __init__(self, config):
        self.config = config.get("severity", {})
        self.thresholds = self.config.get("thresholds", [0.5, 0.7, 0.85, 0.95])
        
    def score(self, anomaly_scores: np.ndarray) -> np.ndarray:
        """
        Calculates severity 0-3 based on thresholds.
        0: Normal/Low Risk
        1: Medium Risk
        2: High Risk
        3: Critical Risk
        """
        severity = np.zeros_like(anomaly_scores, dtype=int)
        
        severity[anomaly_scores >= self.thresholds[0]] = 0 # Low isn't strictly anomaly, but marking threshold
        severity[anomaly_scores >= self.thresholds[1]] = 1
        severity[anomaly_scores >= self.thresholds[2]] = 2
        severity[anomaly_scores >= self.thresholds[3]] = 3
        
        # Adjust 0s that are strictly below min threshold to normal (-1 or 0)
        # Actually standard says anomaly thresholds. We'll use 0 as Normal/Low.
        
        return severity
