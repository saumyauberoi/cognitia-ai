from models import Task
from adaptive import adaptive_system
from datetime import datetime

class DeadlineOptimizationAgent:
    @staticmethod
    def calculate_urgency(task: Task, current_date: datetime) -> float:
        try:
            deadline_date = datetime.strptime(task.deadline, "%Y-%m-%d")
            days_left = (deadline_date - current_date).days
            
            if days_left < 0:
                return 1000.0 # Missed deadline
            if days_left == 0:
                return 100.0
            
            return 10.0 / days_left
        except ValueError:
            return 0.0

class DifficultyAnalysisAgent:
    @staticmethod
    def get_difficulty_penalty(task: Task) -> float:
        return adaptive_system.get_effective_difficulty(task)

class TimeManagementAgent:
    @staticmethod
    def can_fit(hours_needed: float, current_assigned_hours: float, max_hours: float) -> bool:
        return (current_assigned_hours + hours_needed) <= max_hours

class AdaptationAgent:
    @staticmethod
    def needs_replanning(tasks: list[Task], current_date: datetime) -> bool:
        for t in tasks:
            if not t.completed:
                deadline_date = datetime.strptime(t.deadline, "%Y-%m-%d")
                if deadline_date < current_date:
                    return True
        return False

class BurnoutPreventionAgent:
    @staticmethod
    def evaluate_burnout_risk(consecutive_load: float) -> bool:
        # If the user has studied more than 12 hours consecutively without a break day, force recovery
        return consecutive_load >= 12.0
