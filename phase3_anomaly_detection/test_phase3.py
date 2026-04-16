import unittest
import pandas as pd
import numpy as np
from phase3_anomaly_detection import EnsembleDetector

class TestPhase3(unittest.TestCase):
    def setUp(self):
        # Mock features
        self.features = pd.DataFrame(np.random.normal(0, 1, size=(50, 10)))
        self.labels = np.zeros(50, dtype=int)
        self.labels[45:] = 1 # inject anomalies
        self.features.iloc[45:] += 5
        
        # We configure autoencoder to have tiny batch to quickly test
        self.config = {
            "models": {
                "lstm_autoencoder": {"epochs": 2, "batch_size": 16, "sequence_length": 5},
                "xgboost": {"n_estimators": 5}
            }
        }
        self.detector = EnsembleDetector(self.config)
        
    def test_ensemble_pipeline(self):
        # Test Train
        self.detector.train(self.features, self.labels)
        
        # Test Predict
        preds = self.detector.predict(self.features)
        
        self.assertEqual(len(preds), 50)
        self.assertTrue(np.max(preds) <= 1)
        self.assertTrue(np.min(preds) >= 0)
        
if __name__ == '__main__':
    unittest.main()
