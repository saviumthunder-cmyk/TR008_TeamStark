import os
import yaml
import time
import pandas as pd
import numpy as np
import datetime
from sklearn.preprocessing import RobustScaler, StandardScaler, MinMaxScaler

from .frequency_features import FrequencyFeatureExtractor
from .parameter_features import ParameterFeatureExtractor
from .sequence_features import SequenceFeatureExtractor
from .statistical_features import StatisticalFeatureExtractor
from .streaming_features import StreamingFeatureComputer
from .feature_selector import FeatureSelector
from .feature_validator import FeatureValidator

class FeatureEngineeringPipeline:
    def __init__(self, config_path="feature_config.yaml"):
        if isinstance(config_path, str) and os.path.exists(config_path):
            with open(config_path, 'r') as f:
                self.config = yaml.safe_load(f)
        else:
            self.config = config_path if isinstance(config_path, dict) else {
                "windows": {"short": 10},
                "feature_groups": {"frequency": True, "parameters": True, "sequence": True, "statistical": True},
                "scaling": {"method": "robust"}
            }
            
        self.windows = self.config.get("windows", {"short": 10, "medium": 60, "long": 300})
        
        self.freq_ext = FrequencyFeatureExtractor(self.windows)
        self.param_ext = ParameterFeatureExtractor(self.config)
        self.seq_ext = SequenceFeatureExtractor()
        self.stat_ext = StatisticalFeatureExtractor(self.windows)
        self.stream_ext = StreamingFeatureComputer()
        
        self.selector = FeatureSelector(self.config)
        self.validator = FeatureValidator()
        
        scale_method = self.config.get("scaling", {}).get("method", "robust")
        if scale_method == "standard":
            self.scaler = StandardScaler()
        elif scale_method == "minmax":
            self.scaler = MinMaxScaler()
        else:
            self.scaler = RobustScaler()
            
        self.feature_names = []

    def process_batch(self, parsed_logs: pd.DataFrame, is_train=True) -> pd.DataFrame:
        start_time = time.time()
        
        # Ensure timestamp is datetime
        if 'timestamp' in parsed_logs.columns and not pd.api.types.is_datetime64_any_dtype(parsed_logs['timestamp']):
            parsed_logs['timestamp'] = pd.to_datetime(parsed_logs['timestamp'], errors='coerce')
            # drop rows with NaT timestamp
            parsed_logs = parsed_logs.dropna(subset=['timestamp'])

        features_list = []
        
        groups = self.config.get("feature_groups", {})
        
        # 1. Update Streaming State
        if self.config.get("advanced", {}).get("streaming_algorithms"):
            self.stream_ext.update(parsed_logs)
            features_list.append(self.stream_ext.extract(parsed_logs))

        # 2. Extract Groups
        if groups.get("frequency", True):
            freq_feats = self.freq_ext.extract(parsed_logs)
            features_list.append(freq_feats)
            
        if groups.get("parameters", True):
            param_feats = self.param_ext.extract(parsed_logs)
            features_list.append(param_feats)
            
        if groups.get("sequence", True):
            seq_feats = self.seq_ext.extract(parsed_logs)
            features_list.append(seq_feats)
            
        if groups.get("statistical", True):
            stat_feats = self.stat_ext.extract(parsed_logs)
            features_list.append(stat_feats)
            
        # Combine
        if features_list:
            combined = pd.concat(features_list, axis=1)
        else:
            combined = pd.DataFrame(index=parsed_logs.index)
            
        # Drop any non-numeric that slipped through
        combined = combined.select_dtypes(include=[np.number])
        combined.fillna(0, inplace=True)
        
        # Replace inf with 0
        combined.replace([np.inf, -np.inf], 0, inplace=True)
        
        # 3. Selection
        if is_train:
            combined = self.selector.fit_transform(combined)
        else:
            combined = self.selector.transform(combined)
            
        # 4. Scaling
        if not combined.empty:
            cols = combined.columns
            if is_train:
                scaled_arr = self.scaler.fit_transform(combined)
            else:
                scaled_arr = self.scaler.transform(combined)
            combined = pd.DataFrame(scaled_arr, columns=cols, index=combined.index)
            
        self.feature_names = combined.columns.tolist()
        
        # Validate
        self.validator.validate(combined)
        
        self.last_metadata = {
            "window_start": parsed_logs['timestamp'].min() if 'timestamp' in parsed_logs.columns else None,
            "window_end": parsed_logs['timestamp'].max() if 'timestamp' in parsed_logs.columns else None,
            "num_logs_processed": len(parsed_logs),
            "feature_extraction_time_ms": (time.time() - start_time) * 1000
        }
        
        return combined

    def get_sequence_data(self, parsed_logs: pd.DataFrame):
        return {
            "template_sequences": self.seq_ext.get_sequences(parsed_logs),
            "param_sequences": [] # Implementation placeholder
        }
