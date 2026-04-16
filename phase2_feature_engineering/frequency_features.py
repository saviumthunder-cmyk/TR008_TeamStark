import pandas as pd
import numpy as np

class FrequencyFeatureExtractor:
    def __init__(self, windows):
        self.windows = windows  # dict of window names and sizes in seconds
        
    def extract(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Extract frequency-based features using sliding windows.
        Assumes df has 'timestamp' (datetime) and 'template_id' columns.
        """
        features_list = []
        
        # Sort by timestamp to ensure rolling works
        df = df.sort_values('timestamp').copy()
        df.set_index('timestamp', inplace=True)
        
        for w_name, w_size in self.windows.items():
            w_str = f"{w_size}s"
            
            # Simple volume
            vol = df['template_id'].rolling(w_str).count()
            vol.name = f'total_logs_vol_{w_name}'
            
            # Template transition rate can be approximated by number of unique templates in window or jumps
            # Here we just calculate ratio of WARNING/ERROR/FATAL logs if log_level exists
            if 'log_level' in df.columns:
                is_error = df['log_level'].isin(['ERROR', 'FATAL', 'WARN', 'WARNING']).astype(int)
                error_rate = is_error.rolling(w_str).mean()
                error_rate.name = f'error_ratio_{w_name}'
                features_list.append(error_rate)
            
            features_list.append(vol)
            
            # Count of specific templates (one-hot encoding rolling sum for templates)
            # To avoid exploding dimensions, we might just do unique count or specific top templates
            unique_templates_count = df['template_id'].rolling(w_str).apply(lambda x: len(np.unique(x)))
            unique_templates_count.name = f'unique_templates_{w_name}'
            features_list.append(unique_templates_count)
            
        # Reset index back to normal
        result_df = pd.concat(features_list, axis=1).reset_index()
        # Merge back to original df to align rows
        return result_df.drop('timestamp', axis=1)
