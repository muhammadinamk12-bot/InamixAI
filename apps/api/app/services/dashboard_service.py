from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app.models.device import Device
from app.models.link_scan import LinkScan
from app.models.prevention_action import PreventionAction
from app.models.risk_alert import RiskAlert
from app.models.risk_event import RiskEvent
from app.models.session import SessionRecord
from app.services.risk_engine import RiskEngineService


def build_overview(db: Session, *, user_id: str) -> dict:
    latest_risk = (
        db.query(RiskEvent)
        .filter(RiskEvent.user_id == user_id)
        .order_by(desc(RiskEvent.created_at))
        .first()
    )

    suspicious_sessions = (
        db.query(SessionRecord)
        .filter(
            SessionRecord.user_id == user_id,
            SessionRecord.risk_score >= 50,
        )
        .count()
    )

    trusted_devices = (
        db.query(Device)
        .filter(
            Device.user_id == user_id,
            Device.trust_level == "trusted",
        )
        .count()
    )

    recent_actions = (
        db.query(PreventionAction)
        .filter(PreventionAction.user_id == user_id)
        .count()
    )

    recent_link_scans = (
        db.query(LinkScan)
        .filter(LinkScan.user_id == user_id)
        .count()
    )

    open_alerts = (
        db.query(RiskAlert)
        .filter(
            RiskAlert.user_id == user_id,
            RiskAlert.status != "resolved",
        )
        .count()
    )

    critical_alerts = (
        db.query(RiskAlert)
        .filter(
            RiskAlert.user_id == user_id,
            RiskAlert.status != "resolved",
            RiskAlert.severity == "critical",
        )
        .count()
    )

    recent_events = (
        db.query(RiskEvent)
        .filter(RiskEvent.user_id == user_id)
        .order_by(desc(RiskEvent.created_at))
        .limit(8)
        .all()
    )

    timeline = [
        {
            "id": event.id,
            "type": "risk_event",
            "label": event.event_type,
            "severity": event.severity,
            "score": event.final_score,
            "recommended_action": event.recommended_action,
            "created_at": event.created_at.isoformat(),
        }
        for event in recent_events
    ]

    alert_rows = (
        db.query(RiskAlert)
        .filter(RiskAlert.user_id == user_id)
        .order_by(desc(RiskAlert.created_at))
        .limit(5)
        .all()
    )

    recent_alerts = [
        {
            "id": alert.id,
            "title": alert.title,
            "description": alert.description,
            "severity": alert.severity,
            "status": alert.status,
            "priority": alert.priority,
            "recommended_action": alert.recommended_action,
            "is_read": alert.is_read,
            "created_at": alert.created_at.isoformat(),
        }
        for alert in alert_rows
    ]

    severity_counts = (
        db.query(RiskAlert.severity, func.count(RiskAlert.id))
        .filter(RiskAlert.user_id == user_id)
        .group_by(RiskAlert.severity)
        .all()
    )

    severity_breakdown_map = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
    }
    for severity, count in severity_counts:
        severity_breakdown_map[severity] = count

    severity_breakdown = [
        {"severity": "critical", "count": severity_breakdown_map["critical"]},
        {"severity": "high", "count": severity_breakdown_map["high"]},
        {"severity": "medium", "count": severity_breakdown_map["medium"]},
        {"severity": "low", "count": severity_breakdown_map["low"]},
    ]

    event_counts = (
        db.query(RiskEvent.severity, func.count(RiskEvent.id))
        .filter(RiskEvent.user_id == user_id)
        .group_by(RiskEvent.severity)
        .all()
    )

    top_risks = [{"severity": severity, "count": count} for severity, count in event_counts]

    active_risk = latest_risk.final_score if latest_risk else 0

    risk_history_rows = (
        db.query(RiskEvent)
        .filter(RiskEvent.user_id == user_id)
        .order_by(desc(RiskEvent.created_at))
        .limit(10)
        .all()
    )

    risk_history = [
        {
            "id": row.id,
            "score": row.final_score,
            "severity": row.severity,
            "event_type": row.event_type,
            "created_at": row.created_at.isoformat(),
        }
        for row in reversed(risk_history_rows)
    ]

    return {
        "active_risk_score": active_risk,
        "active_risk_band": RiskEngineService._score_to_level(active_risk),
        "suspicious_sessions": suspicious_sessions,
        "trusted_devices": trusted_devices,
        "recent_actions": recent_actions,
        "recent_link_scans": recent_link_scans,
        "open_alerts": open_alerts,
        "critical_alerts": critical_alerts,
        "recent_alerts": recent_alerts,
        "severity_breakdown": severity_breakdown,
        "risk_history": risk_history,
        "event_timeline": timeline,
        "top_risks": top_risks,
    }