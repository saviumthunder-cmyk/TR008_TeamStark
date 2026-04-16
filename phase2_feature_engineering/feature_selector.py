import pandas as pd
from sklearn.feature_selection import mutual_info_classif, VarianceThreshold
import numpy as np

class FeatureSelector:
    def __init__(self, config):
        self.method = config.get('feature_selection', {}).get('method', 'mutual_information')
        self.top_k = config.get('feature_selection', {}).get('top_k', 50)
        self.correlation_threshold = config.get('feature_selection', {}).get('correlation_threshold', 0.95)
        self.selected_features_ = None

    def fit_transform(self, X: pd.DataFrame, y=None) -> pd.DataFrame:
        """
        Removes constant features and highly correlated features.
        If y is provided, uses Mutual Information.
        """
        # 1. Variance threshold
        # Drop non-numeric for selection first
        X_num = X.select_dtypes(include=[np.number])
        if X_num.empty:
            return X
            
        vt = VarianceThreshold(threshold=1e-6)
        try:
            vt.fit(X_num)
            X_num = X_num.loc[:, vt.get_support()]
        except ValueError: # all features are constant
            pass
            
        # 2. Correlation filter
        corr_matrix = X_num.corr().abs()
        upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        to_drop = [column for column in upper.columns if any(upper[column] > self.correlation_threshold)]
        X_num = X_num.drop(columns=to_drop)
        
        # 3. Top K (if y is provided)
        if y is not None and self.method == 'mutual_information' and X_num.shape[1] > self.top_k:
            mi = mutual_info_classif(X_num.fillna(0), y)
            top_k_idx = np.argsort(mi)[-self.top_k:]
            X_num = X_num.iloc[:, top_k_idx]
            
        self.selected_features_ = X_num.columns.tolist()
        
        # merge back non-numeric if needed (though usually features are meant to be numeric)
        return X_num

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        if self.selected_features_ is None:
            return X
        # Keep only selected, add missing with 0
        df = pd.DataFrame(index=X.index)
        for col in self.selected_features_:
            if col in X.columns:
                df[col] = X[col]
            else:
                df[col] = 0
        return df
