from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.metrics import confusion_matrix, classification_report
import numpy as np

class ModelEvaluator:
    def __init__(self):
        pass
        
    def false_positive_rate(self, y_true, y_pred):
        cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
        if cm.shape == (2, 2):
            tn, fp, fn, tp = cm.ravel()
            return fp / (fp + tn) if (fp + tn) > 0 else 0
        return 0
        
    def evaluate(self, predictions: np.ndarray, ground_truth: np.ndarray) -> dict:
        report = {
            "accuracy": accuracy_score(ground_truth, predictions),
            "precision": precision_score(ground_truth, predictions, zero_division=0),
            "recall": recall_score(ground_truth, predictions, zero_division=0),
            "f1_score": f1_score(ground_truth, predictions, zero_division=0),
            "false_positive_rate": self.false_positive_rate(ground_truth, predictions)
        }
        return report
