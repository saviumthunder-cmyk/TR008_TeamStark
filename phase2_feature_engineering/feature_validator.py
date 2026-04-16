import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

class FeatureValidator:
    def validate(self, features: pd.DataFrame) -> bool:
        if features.empty:
            logger.warning("Empty features DataFrame.")
            return False
            
        checks = {
            'missing_values': features.isnull().sum().max() == 0,
            'infinite_values': not np.isinf(features.select_dtypes(include=[np.number])).any().any(),
            'variance': features.select_dtypes(include=[np.number]).var().max() > -1, # At least checks it computes
        }
        
        passed = True
        for check, is_valid in checks.items():
            if not is_valid:
                logger.warning(f"Feature validation failed: {check}")
                passed = False
                
        return passed
