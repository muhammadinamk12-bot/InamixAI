from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class RiskAlertResponse(BaseModel):
    id: str
    user_id: str
    risk_event_id: str
    title: str
    description: str
    severity: str
    status: str
    priority: int
    recommended_action: str
    is_read: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RiskAlertUpdateRequest(BaseModel):
    status: Literal["open", "investigating", "resolved"] | None = None
    is_read: bool | None = None