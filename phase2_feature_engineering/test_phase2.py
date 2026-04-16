import unittest
import pandas as pd
import numpy as np
from phase2_feature_engineering import FeatureEngineeringPipeline

class TestPhase2(unittest.TestCase):
    def setUp(self):
        # Mock logs
        timestamps = pd.date_range(start='2024-01-01', periods=100, freq='S')
        self.data = pd.DataFrame({
            'timestamp': timestamps,
            'template_id': ['T01'] * 100,
            'log_level': ['INFO'] * 100,
            'parameters': [{'latency': i} for i in range(100)]
        })
        self.pipeline = FeatureEngineeringPipeline(config_path={"windows": {"short": 10}})
        
    def test_pipeline(self):
        features = self.pipeline.process_batch(self.data)
        self.assertEqual(len(features), 100)
        self.assertFalse(features.isnull().any().any())
        self.assertTrue(features.shape[1] > 0)
        
if __name__ == '__main__':
    unittest.main()
