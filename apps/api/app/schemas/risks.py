from datetime import datetime
from pydantic import BaseModel


class RiskScoreBreakdown(BaseModel):
    total_score: int
    band: str
    recommended_action: str
    factors: list[dict]
    human_explanation: str


class RiskEventResponse(BaseModel):
    id: str
    event_type: str
    severity: str
    raw_score: int
    final_score: int
    explanation: dict
    recommended_action: str
    created_at: datetime

    model_config = {'from_attributes': True}
