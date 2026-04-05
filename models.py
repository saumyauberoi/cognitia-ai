from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime

class Task(BaseModel):
    id: str
    subject: str
    estimated_hours: float
    deadline: str # YYYY-MM-DD
    base_difficulty: int = Field(..., ge=1, le=10)
    completed: bool = False
    actual_hours: float = 0.0

class UserPreferences(BaseModel):
    max_hours_per_day: float = 8.0
    chronotype: str = "morning"

class StudySlot(BaseModel):
    date: str
    task_id: str
    hours: float
    reasoning: Optional[str] = None
    session_window: Optional[str] = "Flexible"

class Schedule(BaseModel):
    slots: List[StudySlot]
