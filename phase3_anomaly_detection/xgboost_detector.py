import pandas as pd
import numpy as np
import xgboost as xgb

class XGBoostDetector:
    def __init__(self, config):
        self.config = config.get("models", {}).get("xgboost", {})
        self.enabled = self.config.get("enabled", True)
        
        self.params = {
            "max_depth": self.config.get("max_depth", 6),
            "learning_rate": self.config.get("learning_rate", 0.05),
            "n_estimators": self.config.get("n_estimators", 300),
            "subsample": self.config.get("subsample", 0.8),
            "colsample_bytree": self.config.get("colsample_bytree", 0.8),
            "objective": "binary:logistic",
            "eval_metric": "aucpr"
        }
        self.model = xgb.XGBClassifier(**self.params)
        self.is_trained = False
        
    def fit(self, X: pd.DataFrame, y: np.ndarray):
        if not self.enabled or X.empty or y is None:
            return self
            
        X_num = X.select_dtypes(include=[np.number]).fillna(0)
        
        # Compute scale_pos_weight
        num_pos = np.sum(y == 1)
        num_neg = np.sum(y == 0)
        if num_pos > 0:
            scale_pos_weight = num_neg / num_pos
            self.model.set_params(scale_pos_weight=scale_pos_weight)
            
        self.model.fit(X_num, y)
        self.is_trained = True
        return self
        
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if not self.enabled or X.empty or not self.is_trained:
            return np.zeros(len(X))
            
        X_num = X.select_dtypes(include=[np.number]).fillna(0)
        # return probability of anomaly
        return self.model.predict_proba(X_num)[:, 1]
