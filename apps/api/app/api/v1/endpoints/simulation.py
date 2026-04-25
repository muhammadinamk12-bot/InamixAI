from datetime import datetime, timezone
from random import choice, randint
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.audit_log import AuditLog

router = APIRouter(prefix="/simulation", tags=["Live Attack Simulation"])

Severity = Literal["low", "medium", "high", "critical"]


class SimulationEvent(BaseModel):
    id: str
    title: str
    severity: Severity
    risk_delta: int
    surface: str
    ai_summary: str
    recommended_action: str
    created_at: str


class SimulationResponse(BaseModel):
    current_risk_score: int
    previous_risk_score: int
    risk_direction: Literal["up", "down", "stable"]
    event: SimulationEvent
    timeline_event: str
    case_update: str


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


SCENARIOS = [
    {
        "title": "Suspicious login pattern detected",
        "severity": "high",
        "surface": "Device session",
        "risk_delta": 12,
        "ai_summary": "A device session showed unusual login timing and location mismatch.",
        "recommended_action": "Review device trust status and confirm ownership.",
    },
    {
        "title": "Unknown browser session appeared",
        "severity": "critical",
        "surface": "Browser identity",
        "risk_delta": 18,
        "ai_summary": "A new browser session appeared with no trust history and elevated anonymity signals.",
        "recommended_action": "Block session or send to manual review.",
    },
    {
        "title": "Phishing exposure pattern increased",
        "severity": "medium",
        "surface": "Email identity",
        "risk_delta": 8,
        "ai_summary": "Email exposure signals increased across monitored identity surfaces.",
        "recommended_action": "Strengthen sign-in protection and review recovery settings.",
    },
    {
        "title": "Trusted device reduced identity risk",
        "severity": "low",
        "surface": "Trusted device",
        "risk_delta": -10,
        "ai_summary": "A trusted-device confirmation reduced anomaly confidence.",
        "recommended_action": "Continue monitoring trusted device behavior.",
    },
]


@router.get("/live-event", response_model=SimulationResponse)
def get_live_simulation_event(db: Session = Depends(get_db)):
    previous_score = randint(28, 72)
    scenario = choice(SCENARIOS)
    current_score = max(5, min(100, previous_score + scenario["risk_delta"]))

    if current_score > previous_score:
        direction = "up"
    elif current_score < previous_score:
        direction = "down"
    else:
        direction = "stable"

    event = SimulationEvent(
        id=f"sim_{datetime.now(timezone.utc).timestamp()}",
        title=scenario["title"],
        severity=scenario["severity"],
        risk_delta=scenario["risk_delta"],
        surface=scenario["surface"],
        ai_summary=scenario["ai_summary"],
        recommended_action=scenario["recommended_action"],
        created_at=now_utc(),
    )

    timeline_event = f"{event.title} on {event.surface}. Risk moved {direction}."
    case_update = (
        f"Simulation case updated: {event.severity} signal reviewed by prevention engine."
    )

    log = AuditLog(
        id=f"audit_{uuid4().hex}",
        actor_type="system",
        actor_id="inamixai_engine",
        action="simulation_event_created",
        entity_type="simulation",
        entity_id=event.id,
        extra_data={
            "timeline_event": timeline_event,
            "case_update": case_update,
            "risk_before": previous_score,
            "risk_after": current_score,
            "risk_direction": direction,
            "severity": event.severity,
            "surface": event.surface,
            "ai_summary": event.ai_summary,
            "recommended_action": event.recommended_action,
        },
    )

    db.add(log)
    db.commit()

    return SimulationResponse(
        previous_risk_score=previous_score,
        current_risk_score=current_score,
        risk_direction=direction,
        event=event,
        timeline_event=timeline_event,
        case_update=case_update,
    )


@router.get("/timeline")
def get_saved_timeline(db: Session = Depends(get_db)):
    logs = (
        db.query(AuditLog)
        .filter(AuditLog.action == "simulation_event_created")
        .order_by(AuditLog.created_at.desc())
        .limit(20)
        .all()
    )

    return {
        "timeline": [
            {
                "id": log.id,
                "event": log.extra_data.get("timeline_event", "Timeline event"),
                "case_update": log.extra_data.get("case_update", ""),
                "risk_before": log.extra_data.get("risk_before"),
                "risk_after": log.extra_data.get("risk_after"),
                "risk_direction": log.extra_data.get("risk_direction"),
                "severity": log.extra_data.get("severity"),
                "surface": log.extra_data.get("surface"),
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ],
        "total": len(logs),
    }