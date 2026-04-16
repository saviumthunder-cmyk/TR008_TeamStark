import hashlib
import time

class ABTestingFramework:
    def __init__(self):
        self.experiments = {}
        
    def create_experiment(self, name, model_a, model_b):
        exp_id = hashlib.md5(f"{name}_{time.time()}".encode()).hexdigest()[:8]
        self.experiments[exp_id] = {'name': name, 'model_a': model_a, 'model_b': model_b}
        return exp_id
