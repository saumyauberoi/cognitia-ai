import heapq
import copy
from typing import List, Dict, Tuple
from datetime import datetime, timedelta
from models import Task, StudySlot, Schedule, UserPreferences
from agents import DeadlineOptimizationAgent, DifficultyAnalysisAgent, TimeManagementAgent
from explainability import xai_logger

class State:
    def __init__(self, current_date: datetime, remaining_hours: Dict[str, float], schedule: List[StudySlot], g_cost: float):
        self.current_date = current_date
        self.remaining_hours = remaining_hours
        self.schedule = schedule
        self.g_cost = g_cost
        self.consecutive_load = 0.0
        self.h_cost = 0.0
        self.f_cost = 0.0
        
    def __lt__(self, other):
        return self.f_cost < other.f_cost

class Planner:
    def __init__(self, tasks: List[Task], prefs: UserPreferences, start_date: datetime):
        self.tasks = {t.id: t for t in tasks}
        self.prefs = prefs
        self.start_date = start_date

    def calculate_heuristic(self, remaining_hours: Dict[str, float], current_date: datetime) -> float:
        h = 0.0
        for task_id, rem_h in remaining_hours.items():
            if rem_h <= 0:
                continue
            task = self.tasks[task_id]
            # h(n) = remaining study hours + weighted deadline urgency + difficulty penalty
            urgency = DeadlineOptimizationAgent.calculate_urgency(task, current_date)
            diff_penalty = DifficultyAnalysisAgent.get_difficulty_penalty(task)
            h += rem_h + (urgency * 2.0) + diff_penalty
        return h

    def get_csp_daily_assignments(self, remaining_hours: Dict[str, float], current_date: datetime, consecutive_load: float) -> List[List[Dict]]:
        from agents import BurnoutPreventionAgent
        
        valid_assignments = []
        
        # Burnout Prevention
        if BurnoutPreventionAgent.evaluate_burnout_risk(consecutive_load):
            valid_assignments.append([{"task_id": "RECOVERY", "hours": 0.0}])
            return valid_assignments
            
        active_tasks = [(k, v) for k, v in remaining_hours.items() if v > 0]
        if not active_tasks:
            return [[]]
            
        # MRV / Degree Heuristic: Sort tasks by deadline and remaining hours
        active_tasks.sort(key=lambda x: (
            datetime.strptime(self.tasks[x[0]].deadline, "%Y-%m-%d"), 
            x[1]
        ))
        
        assignment = []
        hours_used = 0.0
        
        for task_id, rem_h in active_tasks:
            if hours_used >= self.prefs.max_hours_per_day:
                break
            allocable = min(rem_h, self.prefs.max_hours_per_day - hours_used)
            # Allocate in blocks
            allocable = max(1.0, round(allocable))
            if allocable > rem_h:
                allocable = rem_h # Don't allocate more than needed

            if hours_used + allocable <= self.prefs.max_hours_per_day:
                assignment.append({"task_id": task_id, "hours": allocable})
                hours_used += allocable
                
        valid_assignments.append(assignment)
        return valid_assignments

    def plan(self) -> Schedule:
        initial_remaining = {t.id: t.estimated_hours - t.actual_hours for t in self.tasks.values() if not t.completed and t.estimated_hours > t.actual_hours}
        
        initial_state = State(self.start_date, initial_remaining, [], 0.0)
        initial_state.h_cost = self.calculate_heuristic(initial_remaining, self.start_date)
        initial_state.f_cost = initial_state.g_cost + initial_state.h_cost
        
        open_list = []
        heapq.heappush(open_list, initial_state)
        
        max_iterations = 1000
        iterations = 0
        
        while open_list and iterations < max_iterations:
            iterations += 1
            current = heapq.heappop(open_list)
            
            if sum(current.remaining_hours.values()) <= 0:
                print(f"Optimal path generated in {iterations} iterations.")
                return Schedule(slots=current.schedule)
                
            assignments = self.get_csp_daily_assignments(current.remaining_hours, current.current_date, current.consecutive_load)
            for assignment in assignments:
                new_remaining = copy.deepcopy(current.remaining_hours)
                new_schedule = copy.deepcopy(current.schedule)
                daily_cost = 0.0
                date_str = current.current_date.strftime("%Y-%m-%d")
                
                if assignment and assignment[0]["task_id"] == "RECOVERY":
                    reasoning = xai_logger.log_decision(
                        task_id="RECOVERY", date=date_str,
                        heuristics="Burnout Prevention Agent activated", decision_type="Hard Constraint"
                    )
                    new_schedule.append(StudySlot(
                        date=date_str, task_id="* DEEP REST / RECOVERY", hours=0, reasoning=reasoning, session_window="All Day"
                    ))
                    new_load = 0.0
                else:
                    for alloc in assignment:
                        t_id = alloc["task_id"]
                        hrs = alloc["hours"]
                        new_remaining[t_id] -= hrs
                        task = self.tasks[t_id]
                        urgency = DeadlineOptimizationAgent.calculate_urgency(task, current.current_date)
                        diff = DifficultyAnalysisAgent.get_difficulty_penalty(task)
                        
                        reasoning = xai_logger.log_decision(
                            task_id=t_id,
                            date=date_str,
                            heuristics=f"Urgency: {urgency:.2f}, Diff penalty: {diff:.2f}",
                            decision_type="A* H(n) + CSP-MRV"
                        )
                        
                        session_window = "Flexible"
                        if self.prefs.chronotype == "morning":
                            session_window = f"08:00 - {int(8+hrs):02d}:00"
                        elif self.prefs.chronotype == "night":
                            session_window = f"20:00 - {int(20+hrs):02d}:00"
                            
                        new_schedule.append(StudySlot(
                            date=date_str, task_id=t_id, hours=hrs, reasoning=reasoning, session_window=session_window
                        ))
                        daily_cost += hrs
                    new_load = current.consecutive_load + daily_cost
                    
                next_date = current.current_date + timedelta(days=1)
                penalty = 0.0
                for t_id, rem_h in new_remaining.items():
                    if rem_h > 0:
                        dead_date = datetime.strptime(self.tasks[t_id].deadline, "%Y-%m-%d")
                        if next_date > dead_date:
                            penalty += 500.0 # Heavy cost
                
                new_state = State(next_date, new_remaining, new_schedule, current.g_cost + daily_cost + penalty)
                new_state.consecutive_load = new_load
                new_state.h_cost = self.calculate_heuristic(new_remaining, next_date)
                new_state.f_cost = new_state.g_cost + new_state.h_cost
                
                heapq.heappush(open_list, new_state)
                
        return Schedule(slots=[])
