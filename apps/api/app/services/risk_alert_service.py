from sqlalchemy.orm import Session

from app.models.risk_alert import RiskAlert
from app.models.risk_event import RiskEvent
from app.services.utils import new_id


def build_alert_title(event: RiskEvent) -> str:
    return f"{event.severity.upper()} risk detected: {event.event_type.replace('_', ' ')}"


def build_alert_description(event: RiskEvent) -> str:
    action = event.recommended_action or "review"
    return (
        f"A {event.severity} risk event was detected with score {event.final_score}. "
        f"Recommended action: {action}."
    )


def build_alert_priority(event: RiskEvent) -> int:
    severity_map = {
        "critical": 95,
        "high": 80,
        "medium": 60,
        "low": 35,
    }
    return severity_map.get(event.severity, 50)


def create_alert_for_event(db: Session, *, event: RiskEvent) -> RiskAlert:
    alert = RiskAlert(
        id=new_id("alert"),
        user_id=event.user_id,
        risk_event_id=event.id,
        title=build_alert_title(event),
        description=build_alert_description(event),
        severity=event.severity,
        status="open",
        priority=build_alert_priority(event),
        recommended_action=event.recommended_action or "review",
        is_read=False,
    )
    db.add(alert)
    db.flush()
    return alert