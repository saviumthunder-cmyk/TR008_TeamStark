import pandas as pd
from datasketch import HyperLogLog, CountMinSketch

class StreamingFeatureComputer:
    def __init__(self):
        self.hll_users = HyperLogLog(p=10) # ~1% error
        self.cms_templates = CountMinSketch(w=2000, d=5)
        
    def update(self, df: pd.DataFrame):
        # Flatten and extract
        for _, row in df.iterrows():
            # Template CMS
            tid = str(row.get('template_id', 'unknown'))
            self.cms_templates.add(tid.encode('utf8'))
            
            # HLL for users if we can extract it
            # This is simplified for speed
            params_str = str(row.get('parameters', '{}'))
            if 'user_id' in params_str:
                # Naive fast extraction
                # Real implementation would parse json, but we are simulating streaming speed
                pass
                
    def extract(self, df: pd.DataFrame) -> pd.DataFrame:
        features = pd.DataFrame(index=df.index)
        
        freqs = []
        for tid in df['template_id'].astype(str):
            freqs.append(self.cms_templates.query(tid.encode('utf8')))
            
        features['streaming_template_freq'] = freqs
        return features
