from fastapi import FastAPI
from pydantic import BaseModel
from scheduler.agent import run_scheduling_agent
from scheduler.db import list_bookings

app = FastAPI(
    title="Constraint-Aware Multi-User Scheduling Agent",
    description="LLM tool-calling scheduling interface backed by relational SQL interval constraint checks.",
    version="1.0.0",
)


class SchedulePrompt(BaseModel):
    request: str


@app.post("/schedule")
def schedule_meeting(payload: SchedulePrompt):
    return run_scheduling_agent(payload.request)


@app.get("/bookings")
def get_all_bookings():
    return {"bookings": list_bookings()}
