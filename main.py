from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Dict
from datetime import datetime, timedelta
import os

from models import Task, UserPreferences, Schedule
from planner import Planner
from explainability import xai_logger
from adaptive import adaptive_system

app = FastAPI(title="Adaptive AI Study Planner")

state_store = {
    "tasks": [],
    "prefs": UserPreferences(),
    "schedule": None,
    "current_date": datetime.now().strftime("%Y-%m-%d")
}

class SetupRequest(BaseModel):
    tasks: List[Task]
    prefs: UserPreferences
    current_date: str

class TrackPerformanceRequest(BaseModel):
    task_id: str
    actual_hours: float
    completed: bool

@app.post("/api/setup")
def setup_planner(req: SetupRequest):
    state_store["tasks"] = req.tasks
    state_store["prefs"] = req.prefs
    state_store["current_date"] = req.current_date
    return {"message": "Setup successful and tasks loaded."}

@app.post("/api/plan", response_model=Dict)
def generate_plan():
    if not state_store["tasks"]:
        raise HTTPException(status_code=400, detail="No tasks found. Please load data first.")
        
    xai_logger.clear()
    start_date = datetime.strptime(state_store["current_date"], "%Y-%m-%d")
    
    planner = Planner(state_store["tasks"], state_store["prefs"], start_date)
    schedule = planner.plan()
    state_store["schedule"] = schedule
    
    return {
        "schedule": [s.model_dump() for s in schedule.slots] if schedule else [],
        "logs": xai_logger.get_logs()
    }

@app.post("/api/track")
def track_performance(req: TrackPerformanceRequest):
    task = next((t for t in state_store["tasks"] if t.id == req.task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
        
    task.actual_hours += req.actual_hours
    task.completed = req.completed
    
    new_mult = adaptive_system.track_performance(task, req.actual_hours)
    
    return {"message": f"Performance tracked. New difficulty multiplier for {task.subject}: {new_mult:.2f}"}

@app.post("/api/chaos")
def inject_chaos():
    import random
    if not state_store["tasks"]:
        raise HTTPException(status_code=400, detail="No tasks to perturb.")

    tasks = [t for t in state_store["tasks"] if not t.completed]
    if not tasks:
        raise HTTPException(status_code=400, detail="All tasks completed.")

    event = random.choice(["shrink_hours", "increase_difficulty", "shorten_deadline"])
    msg = ""

    if event == "shrink_hours":
        # Simulate illness: Reduce max daily hours
        state_store["prefs"].max_hours_per_day = max(2.0, state_store["prefs"].max_hours_per_day / 2)
        msg = "Chaos! User fell ill. Max daily study hours halved."
    elif event == "increase_difficulty":
        t = random.choice(tasks)
        t.estimated_hours += 5.0 # Sudden scope increase
        t.base_difficulty = min(10, t.base_difficulty + 2)
        msg = f"Chaos! Subject '{t.subject}' scope expanded unexpectedly (+5 hrs)."
    elif event == "shorten_deadline":
        t = random.choice(tasks)
        # decrease deadline by 2 days
        try:
            d = datetime.strptime(t.deadline, "%Y-%m-%d")
            d = d - timedelta(days=2)
            t.deadline = d.strftime("%Y-%m-%d")
            msg = f"Chaos! Deadline for '{t.subject}' brought forward by 2 days!"
        except:
            pass

    return {"message": msg}

@app.get("/api/state")
def get_state():
    return state_store

# Ensure frontend dir exists to prevent startup crash
os.makedirs("frontend", exist_ok=True)
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
