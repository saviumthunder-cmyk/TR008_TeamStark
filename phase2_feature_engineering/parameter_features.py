import pandas as pd
import numpy as np
import json

class ParameterFeatureExtractor:
    def __init__(self, config):
        self.num_params = config.get('parameter_types', {}).get('numeric', [])
        
    def extract(self, df: pd.DataFrame) -> pd.DataFrame:
        features = pd.DataFrame(index=df.index)
        
        if 'parameters' not in df.columns:
            return features
            
        # Fast flattening of parameter dictionaries
        # Convert JSON strings to dicts if needed
        params_col = df['parameters'].apply(lambda x: json.loads(x) if isinstance(x, str) else (x or {}))
        
        # We look for numeric values based on config naming convention
        # As it's costly to do it perfectly dynamically, we extract numeric items broadly.
        extracted_df = pd.json_normalize(params_col)
        
        # Filter columns that look numeric
        numeric_cols = extracted_df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            col_data = extracted_df[col].fillna(0)
            
            # Z-score within a fixed simple rolling window (e.g. 100 periods)
            rolling_mean = col_data.rolling(window=100, min_periods=1).mean()
            rolling_std = col_data.rolling(window=100, min_periods=1).std().replace(0, 1)
            features[f'param_{col}_zscore'] = (col_data - rolling_mean) / rolling_std
            
            # Rate of change
            features[f'param_{col}_roc'] = col_data.diff().fillna(0)
            
        # Categorical cardinality tracking via cumcount or similar
        cat_cols = extracted_df.select_dtypes(exclude=[np.number]).columns
        for col in cat_cols:
            if col in self.num_params: continue # sanity check
            # New value binary (1 if first time seen)
            features[f'param_{col}_is_new'] = (~extracted_df[col].duplicated()).astype(int)
            
        return features.fillna(0)
