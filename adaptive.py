from typing import Dict, List
from models import Task

class AdaptiveLearningSystem:
    def __init__(self):
        self.subject_difficulty_multipliers: Dict[str, float] = {}
        
    def track_performance(self, task: Task, actual_hours: float):
        if task.subject not in self.subject_difficulty_multipliers:
            self.subject_difficulty_multipliers[task.subject] = 1.0
            
        ratio = actual_hours / task.estimated_hours if task.estimated_hours > 0 else 1.0
        
        alpha = 0.3
        current_mult = self.subject_difficulty_multipliers[task.subject]
        new_mult = (1 - alpha) * current_mult + alpha * ratio
        
        new_mult = max(0.5, min(3.0, new_mult))
        self.subject_difficulty_multipliers[task.subject] = new_mult
        
        return new_mult

    def get_effective_difficulty(self, task: Task) -> float:
        mult = self.subject_difficulty_multipliers.get(task.subject, 1.0)
        return task.base_difficulty * mult

    def get_adjusted_hours(self, task: Task) -> float:
        mult = self.subject_difficulty_multipliers.get(task.subject, 1.0)
        return max(1.0, task.estimated_hours * mult)  # Ensure at least 1 hour

adaptive_system = AdaptiveLearningSystem()
