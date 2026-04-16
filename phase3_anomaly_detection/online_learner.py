class OnlineLearner:
    def __init__(self, detector):
        self.detector = detector
        
    def update(self, features, labels=None):
        # Isolation Forest specific incremental fit isn't natively supported in sklearn
        # but we could implement River / Mondrian forest or simply retrain
        pass
        
    def detect_drift(self, features):
        return False
