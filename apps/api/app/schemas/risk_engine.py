from typing import List, Literal, Optional

from pydantic import BaseModel, Field


RiskLevel = Literal["low", "medium", "high", "critical"]
SurfaceType = Literal[
    "email",
    "phone",
    "device",
    "dark_web",
    "document",
    "account",
    "social",
    "financial",
]


class RiskSignalInput(BaseModel):
    type: SurfaceType
    label: str = Field(..., min_length=1, max_length=120)
    value: Optional[str] = Field(default=None, max_length=255)

    is_verified: bool = False
    is_exposed: bool = False
    breach_count: int = 0
    suspicious_activity_count: int = 0
    failed_login_attempts: int = 0
    reused_across_services: bool = False
    linked_to_sensitive_account: bool = False
    has_mfa: bool = False
    recent_change_detected: bool = False
    geo_anomaly_detected: bool = False
    phishing_reports: int = 0


class RiskEngineRequest(BaseModel):
    user_id: Optional[str] = None
    signals: List[RiskSignalInput] = Field(default_factory=list)


class PreventionAction(BaseModel):
    title: str
    description: str
    priority: Literal["now", "today", "soon"]
    category: Literal[
        "authentication",
        "exposure",
        "recovery",
        "monitoring",
        "identity_hardening",
    ]


class SignalRiskResult(BaseModel):
    type: SurfaceType
    label: str
    score: int
    level: RiskLevel
    reasons: List[str]
    recommended_actions: List[PreventionAction]


class RiskEngineResponse(BaseModel):
    overall_score: int
    overall_level: RiskLevel
    summary: str
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    signals: List[SignalRiskResult]
    top_actions: List[PreventionAction]