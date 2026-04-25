from datetime import datetime
from pydantic import BaseModel


class SessionIntakeRequest(BaseModel):
    email: str
    device_fingerprint: str
    device_name: str
    platform: str
    browser: str
    ip_address: str
    geo_country: str | None = None
    geo_city: str | None = None
    login_hour: int | None = None
    failed_attempts: int = 0
    ip_reputation: str = 'unknown'


class SessionResponse(BaseModel):
    id: str
    ip_address: str
    geo_country: str | None = None
    geo_city: str | None = None
    login_at: datetime
    last_activity_at: datetime
    session_status: str
    risk_score: int
    anomaly_flags: dict

    model_config = {'from_attributes': True}
