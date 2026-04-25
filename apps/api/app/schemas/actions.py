from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PreventionActionBase(BaseModel):
    action_type: str
    notes: Optional[str] = None


class PreventionActionCreate(PreventionActionBase):
    risk_event_id: Optional[str] = None


class PreventionActionResponse(PreventionActionBase):
    id: str
    user_id: str
    action_status: str
    triggered_by: str
    created_at: datetime

    class Config:
        from_attributes = True