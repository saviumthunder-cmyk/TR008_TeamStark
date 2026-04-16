import numpy as np

class FalsePositiveReductionPipeline:
    def __init__(self):
        self.patterns = ["^Timeout", "Database connection pool"]
        
    def analyze_false_positives(self, fp_samples):
        return {
            'patterns': self.patterns,
            'suggested_rules': ["Ignore isolated timeouts during off-peak hours"],
            'actionable_insights': "High concentration of FPs from template T003"
        }
        
    def implement_consensus_alerting(self, predictions_over_time):
        consensus_window = 3
        min_agreement = 0.6
        alerts = []
        for i in range(len(predictions_over_time) - consensus_window + 1):
            window = predictions_over_time[i:i+consensus_window]
            alerts.append(1 if np.mean(window) >= min_agreement else 0)
        alerts = [0]*(consensus_window-1) + alerts
        return np.array(alerts)
