import numpy as np

class AdaptiveThreshold:
    def __init__(self, config):
        self.config = config.get("threshold", {})
        self.method = self.config.get("method", "adaptive_percentile")
        self.percentile = self.config.get("percentile", 95)
        self.min_th = self.config.get("min_threshold", 0.5)
        self.max_th = self.config.get("max_threshold", 0.95)
        self.history = []
        
    def fit(self, scores: np.ndarray):
        self.history = list(scores)
        
    def get_threshold(self) -> float:
        if not self.history:
            return self.min_th
            
        if self.method == "adaptive_percentile":
            th = np.percentile(self.history[-1000:], self.percentile)
        elif self.method == "mad":
            median = np.median(self.history[-1000:])
            mad = np.median(np.abs(self.history[-1000:] - median))
            th = median + 3 * mad
        else:
            th = self.min_th
            
        return float(np.clip(th, self.min_th, self.max_th))
        
    def update(self, scores: np.ndarray):
        self.history.extend(scores)
        # keep last 5000 elements to prevent memory leak
        if len(self.history) > 5000:
            self.history = self.history[-5000:]
