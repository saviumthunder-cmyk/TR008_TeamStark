import pandas as pd
import numpy as np

class SequenceFeatureExtractor:
    def __init__(self, n_gram_size=3):
        self.n_gram_size = n_gram_size
        
        # Simple history for transition probs
        self.transitions = {} 
        
    def extract(self, df: pd.DataFrame) -> pd.DataFrame:
        features = pd.DataFrame(index=df.index)
        
        if 'template_id' not in df.columns:
            return features
            
        templates = df['template_id'].values
        
        trans_probs = np.zeros(len(templates))
        sequence_length_before_change = np.zeros(len(templates))
        
        current_streak = 0
        last_t = None
        
        for i, t in enumerate(templates):
            if last_t is not None:
                # Update transition counts
                pair = (last_t, t)
                if last_t not in self.transitions:
                    self.transitions[last_t] = {}
                self.transitions[last_t][t] = self.transitions[last_t].get(t, 0) + 1
                
                # Calculate probability simple
                total_from_last = sum(self.transitions[last_t].values())
                trans_probs[i] = self.transitions[last_t][t] / total_from_last
                
                if t == last_t:
                    current_streak += 1
                else:
                    current_streak = 0
            else:
                trans_probs[i] = 1.0 # First item default prob
                
            sequence_length_before_change[i] = current_streak
            last_t = t
            
        features['transition_prob'] = trans_probs
        features['seq_len_before_change'] = sequence_length_before_change
        
        return features

    def get_sequences(self, df: pd.DataFrame, max_len=10):
        # Generate sequence list for LSTM
        # Very simple windowing over templates
        try:
            template_ids = df['template_id'].astype('category').cat.codes.values
        except:
            template_ids = np.zeros(len(df), dtype=int)
            
        sequences = []
        for i in range(len(template_ids)):
            start = max(0, i - max_len + 1)
            seq = template_ids[start:i+1].tolist()
            # Pad sequence if needed or keep as variable length
            sequences.append(seq)
            
        return sequences
