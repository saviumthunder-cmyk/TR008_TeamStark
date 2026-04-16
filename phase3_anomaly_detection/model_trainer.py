from .ensemble_detector import EnsembleDetector

class ModelTrainer:
    def __init__(self, config=None):
        self.detector = EnsembleDetector(config)
        
    def train(self, features, labels=None):
        self.detector.train(features, labels)
        
        # In a full implementation, we'd add hyperparam optimization here
        return self.detector
