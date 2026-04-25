from datetime import datetime
from typing import List
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query

from app.schemas.actions import PreventionActionCreate, PreventionActionResponse

router = APIRouter(prefix="/actions", tags=["actions"])


FAKE_ACTIONS_DB = [
    {
        "id": str(uuid4()),
        "user_id": "demo-user",
        "risk_event_id": "risk-001",
        "action_type": "challenge_session",
        "notes": "User asked to complete step-up verification.",
        "action_status": "completed",
        "triggered_by": "system",
        "created_at": datetime.utcnow(),
    },
    {
        "id": str(uuid4()),
        "user_id": "demo-user",
        "risk_event_id": "risk-002",
        "action_type": "block_session",
        "notes": "Blocked suspicious session from unknown device.",
        "action_status": "completed",
        "triggered_by": "system",
        "created_at": datetime.utcnow(),
    },
]


@router.get("/", response_model=List[PreventionActionResponse])
def list_actions(user_id: str = Query(default="demo-user")):
    return [item for item in FAKE_ACTIONS_DB if item["user_id"] == user_id]


@router.post("/", response_model=PreventionActionResponse)
def create_action(payload: PreventionActionCreate):
    new_action = {
        "id": str(uuid4()),
        "user_id": "demo-user",
        "risk_event_id": payload.risk_event_id,
        "action_type": payload.action_type,
        "notes": payload.notes,
        "action_status": "pending",
        "triggered_by": "user",
        "created_at": datetime.utcnow(),
    }
    FAKE_ACTIONS_DB.append(new_action)
    return new_action


@router.get("/{action_id}", response_model=PreventionActionResponse)
def get_action(action_id: str):
    for item in FAKE_ACTIONS_DB:
        if item["id"] == action_id:
            return item
    raise HTTPException(status_code=404, detail="Action not found")


@router.post("/{action_id}/complete", response_model=PreventionActionResponse)
def complete_action(action_id: str):
    for item in FAKE_ACTIONS_DB:
        if item["id"] == action_id:
            item["action_status"] = "completed"
            item["notes"] = (item.get("notes") or "") + " Completed by operator."
            return item
    raise HTTPException(status_code=404, detail="Action not found")


@router.post("/{action_id}/fail", response_model=PreventionActionResponse)
def fail_action(action_id: str):
    for item in FAKE_ACTIONS_DB:
        if item["id"] == action_id:
            item["action_status"] = "failed"
            item["notes"] = (item.get("notes") or "") + " Marked failed."
            return item
    raise HTTPException(status_code=404, detail="Action not found")