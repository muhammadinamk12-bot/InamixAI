from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.risk_alert import RiskAlert
from app.models.user import User

router = APIRouter(prefix="/alerts", tags=["Alerts Engine"])


def now():
    return datetime.now(timezone.utc).isoformat()


def get_or_create_user(db: Session) -> User:
    user = db.query(User).first()

    if user:
        return user

    user = User(
        id="user_1",
        full_name="Muhammad Inam",
        email="inam@test.com",
        password_hash="test",
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def seed_alerts_if_empty(db: Session, user: User):
    existing = db.query(RiskAlert).filter(RiskAlert.user_id == user.id).count()

    if existing > 0:
        return

    alerts = [
        RiskAlert(
            id="alert_device_anomaly",
            user_id=user.id,
            risk_event_id="risk_event_device_anomaly",
            title="Suspicious device behavior detected",
            description="A device showed abnormal login pattern inconsistent with your history.",
            severity="high",
            status="open",
            priority=90,
            recommended_action="review_device",
            is_read=False,
        ),
        RiskAlert(
            id="alert_geo_shift",
            user_id=user.id,
            risk_event_id="risk_event_geo_shift",
            title="Unusual geographic login",
            description="Login attempt detected from a new region.",
            severity="medium",
            status="open",
            priority=60,
            recommended_action="verify_login",
            is_read=False,
        ),
    ]

    db.add_all(alerts)
    db.commit()


def ai_explanation(alert: RiskAlert) -> str:
    if alert.id == "alert_device_anomaly":
        return (
            "The system detected a mismatch in device fingerprint and location pattern. "
            "This may indicate unauthorized access attempt."
        )

    if alert.id == "alert_geo_shift":
        return (
            "A sudden change in geographic pattern increases risk of credential misuse."
        )

    return "The prevention engine identified this signal as relevant to identity protection."


@router.get("/")
def get_alerts(db: Session = Depends(get_db)):
    user = get_or_create_user(db)
    seed_alerts_if_empty(db, user)

    alerts = (
        db.query(RiskAlert)
        .filter(RiskAlert.user_id == user.id)
        .order_by(RiskAlert.created_at.desc())
        .all()
    )

    return {
        "alerts": [
            {
                "id": alert.id,
                "title": alert.title,
                "description": alert.description,
                "severity": alert.severity,
                "status": alert.status,
                "priority": alert.priority,
                "recommended_action": alert.recommended_action,
                "ai_explanation": ai_explanation(alert),
                "created_at": alert.created_at.isoformat()
                if alert.created_at
                else now(),
            }
            for alert in alerts
        ],
        "total": len(alerts),
    }