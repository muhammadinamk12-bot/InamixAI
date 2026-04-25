from pydantic import BaseModel


class DashboardOverview(BaseModel):
    active_risk_score: int
    active_risk_band: str
    suspicious_sessions: int
    trusted_devices: int
    recent_actions: int
    recent_link_scans: int
    event_timeline: list[dict]
    top_risks: list[dict]
