from datetime import datetime
from pydantic import BaseModel, HttpUrl


class LinkScanRequest(BaseModel):
    url: str
    email: str | None = None


class LinkScanResponse(BaseModel):
    id: str
    url: str
    normalized_url: str
    domain: str
    risk_score: int
    verdict: str
    reasons: dict
    created_at: datetime

    model_config = {'from_attributes': True}
