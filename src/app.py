"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
from pathlib import Path

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# Database-backed activities + admin
from sqlalchemy.orm import Session
from .db import SessionLocal, engine
from .models import Base, Activity
import json
import uuid

# Create tables
Base.metadata.create_all(bind=engine)

# Load teachers (for a minimal admin flow)
try:
    with open(os.path.join(current_dir, "teachers.json"), "r") as fh:
        TEACHERS = json.load(fh).get("teachers", [])
except Exception:
    TEACHERS = []

# Very small in-memory token store: token -> username
ADMIN_TOKENS = {}

# Initial activities used to populate the DB on first run
INITIAL_ACTIVITIES = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Soccer Team": {
        "description": "Join the school soccer team and compete in matches",
        "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
        "max_participants": 22,
        "participants": ["liam@mergington.edu", "noah@mergington.edu"]
    },
    "Basketball Team": {
        "description": "Practice and play basketball with the school team",
        "schedule": "Wednesdays and Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["ava@mergington.edu", "mia@mergington.edu"]
    },
    "Art Club": {
        "description": "Explore your creativity through painting and drawing",
        "schedule": "Thursdays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["amelia@mergington.edu", "harper@mergington.edu"]
    },
    "Drama Club": {
        "description": "Act, direct, and produce plays and performances",
        "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
        "max_participants": 20,
        "participants": ["ella@mergington.edu", "scarlett@mergington.edu"]
    },
    "Math Club": {
        "description": "Solve challenging problems and participate in math competitions",
        "schedule": "Tuesdays, 3:30 PM - 4:30 PM",
        "max_participants": 10,
        "participants": ["james@mergington.edu", "benjamin@mergington.edu"]
    },
    "Debate Team": {
        "description": "Develop public speaking and argumentation skills",
        "schedule": "Fridays, 4:00 PM - 5:30 PM",
        "max_participants": 12,
        "participants": ["charlotte@mergington.edu", "henry@mergington.edu"]
    }
}

# Populate DB from the initial in-memory list if the table is empty
def init_db_from_memory():
    db = SessionLocal()
    try:
        count = db.query(Activity).count()
        if count == 0:
            for name, info in INITIAL_ACTIVITIES.items():
                act = Activity(
                    name=name,
                    description=info.get("description"),
                    schedule=info.get("schedule"),
                    max_participants=info.get("max_participants"),
                )
                act.participants = info.get("participants", [])
                db.add(act)
            db.commit()
    finally:
        db.close()

init_db_from_memory()


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    db = SessionLocal()
    try:
        results = db.query(Activity).all()
        out = {}
        for r in results:
            out[r.name] = {
                "description": r.description,
                "schedule": r.schedule,
                "max_participants": r.max_participants,
                "participants": r.participants,
            }
        return out
    finally:
        db.close()


def require_admin_token(token: str):
    if not token or token not in ADMIN_TOKENS:
        raise HTTPException(status_code=401, detail="Admin token required or invalid")


@app.post("/admin/login")
def admin_login(username: str, password: str):
    for t in TEACHERS:
        if t.get("username") == username and t.get("password") == password:
            token = str(uuid.uuid4())
            ADMIN_TOKENS[token] = username
            return {"token": token}
    raise HTTPException(status_code=401, detail="Invalid credentials")


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str, x_admin_token: str = None):
    """Register a student for an activity (admin-only)"""
    require_admin_token(x_admin_token)
    db = SessionLocal()
    try:
        act = db.query(Activity).filter(Activity.name == activity_name).first()
        if not act:
            raise HTTPException(status_code=404, detail="Activity not found")
        if email in act.participants:
            raise HTTPException(status_code=400, detail="Student is already signed up")
        parts = act.participants
        parts.append(email)
        act.participants = parts
        db.add(act)
        db.commit()
        return {"message": f"Signed up {email} for {activity_name}"}
    finally:
        db.close()


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(activity_name: str, email: str, x_admin_token: str = None):
    """Unregister a student from an activity (admin-only)"""
    require_admin_token(x_admin_token)
    db = SessionLocal()
    try:
        act = db.query(Activity).filter(Activity.name == activity_name).first()
        if not act:
            raise HTTPException(status_code=404, detail="Activity not found")
        if email not in act.participants:
            raise HTTPException(status_code=400, detail="Student is not signed up for this activity")
        parts = act.participants
        parts.remove(email)
        act.participants = parts
        db.add(act)
        db.commit()
        return {"message": f"Unregistered {email} from {activity_name}"}
    finally:
        db.close()