from typing import List, Literal, Optional

from fastapi import APIRouter
from pydantic import BaseModel, EmailStr, Field


router = APIRouter()


RiskLevel = Literal["low", "medium", "high", "critical"]
DecisionType = Literal["allow", "review", "challenge", "block"]
SignalCategory = Literal["identity", "device", "network", "coverage"]


class IdentitySurface(BaseModel):
    type: str
    value: str
    label: Optional[str] = None


class IdentityScanRequest(BaseModel):
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    ip_address: Optional[str] = None
    device_id: Optional[str] = None
    surfaces: List[IdentitySurface] = Field(default_factory=list)


class ScanSignal(BaseModel):
    code: str
    title: str
    description: str
    severity: RiskLevel
    score: int
    category: SignalCategory


class PreventionAction(BaseModel):
    action: str
    title: str
    description: str
    priority: Literal["now", "today", "soon"]


class IdentityScanResponse(BaseModel):
    status: str
    risk_score: int
    confidence_score: int
    risk_level: RiskLevel
    decision: DecisionType
    summary: str
    signals: List[ScanSignal]
    recommended_actions: List[PreventionAction]


def clamp(value: int):
    return max(0, min(value, 100))


def risk_level(score: int) -> RiskLevel:
    if score >= 85:
        return "critical"
    if score >= 65:
        return "high"
    if score >= 35:
        return "medium"
    return "low"


def decision_from_score(score: int) -> DecisionType:
    if score >= 85:
        return "block"
    if score >= 65:
        return "challenge"
    if score >= 35:
        return "review"
    return "allow"


@router.post("/run", response_model=IdentityScanResponse)
async def run_scan(payload: IdentityScanRequest):
    signals: List[ScanSignal] = []
    actions: List[PreventionAction] = []

    risk = 10
    confidence = 50

    # EMAIL
    if payload.email:
        email = payload.email.lower()

        if "@" in email:
            domain = email.split("@")[-1]
            if domain in ["gmail.com", "yahoo.com", "hotmail.com"]:
                signals.append(
                    ScanSignal(
                        code="FREE_EMAIL",
                        title="Free email provider",
                        description="Lower trust email domain detected",
                        severity="medium",
                        score=10,
                        category="identity",
                    )
                )
                risk += 10

        if any(x in email for x in ["test", "fake", "temp"]):
            signals.append(
                ScanSignal(
                    code="SUSPICIOUS_EMAIL",
                    title="Suspicious email pattern",
                    description="Likely disposable or fake email",
                    severity="high",
                    score=20,
                    category="identity",
                )
            )
            risk += 20

    # PHONE
    if payload.phone:
        digits = "".join(c for c in payload.phone if c.isdigit())
        if len(digits) < 10:
            signals.append(
                ScanSignal(
                    code="WEAK_PHONE",
                    title="Weak phone signal",
                    description="Phone number not reliable",
                    severity="medium",
                    score=12,
                    category="identity",
                )
            )
            risk += 12

    # IP
    if payload.ip_address:
        if payload.ip_address.startswith(("192.168", "10.", "172.")):
            signals.append(
                ScanSignal(
                    code="PRIVATE_IP",
                    title="Private network",
                    description="Internal IP reduces confidence",
                    severity="low",
                    score=6,
                    category="network",
                )
            )
            risk += 6

    # DEVICE
    if payload.device_id and len(payload.device_id) < 8:
        signals.append(
            ScanSignal(
                code="WEAK_DEVICE",
                title="Weak device fingerprint",
                description="Device ID too short",
                severity="medium",
                score=10,
                category="device",
            )
        )
        risk += 10

    # SURFACE COVERAGE
    if len(payload.surfaces) == 0:
        signals.append(
            ScanSignal(
                code="NO_COVERAGE",
                title="No identity coverage",
                description="No linked identity surfaces",
                severity="high",
                score=20,
                category="coverage",
            )
        )
        risk += 20
        confidence -= 20

    # ACTIONS
    if risk >= 65:
        actions.append(
            PreventionAction(
                action="step_up_verification",
                title="Require verification",
                description="User should pass stronger checks",
                priority="now",
            )
        )

    if len(payload.surfaces) == 0:
        actions.append(
            PreventionAction(
                action="connect_surfaces",
                title="Connect identity surfaces",
                description="Add email, device, or documents",
                priority="today",
            )
        )

    risk = clamp(risk)
    confidence = clamp(confidence)

    level = risk_level(risk)
    decision = decision_from_score(risk)

    summary = f"{level.upper()} risk with {len(signals)} signals. Decision: {decision}."

    return IdentityScanResponse(
        status="completed",
        risk_score=risk,
        confidence_score=confidence,
        risk_level=level,
        decision=decision,
        summary=summary,
        signals=signals,
        recommended_actions=actions,
    )