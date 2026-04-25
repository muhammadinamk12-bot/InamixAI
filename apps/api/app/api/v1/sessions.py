from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.risk_event import RiskEvent
from app.models.session import SessionRecord
from app.models.user import User
from app.schemas.sessions import SessionIntakeRequest, SessionResponse
from app.services.anomaly_detector import detect_session_anomalies
from app.services.device_service import get_or_create_device
from app.services.risk_alert_service import create_alert_for_event
from app.services.risk_engine import score_session
from app.services.utils import new_id

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("/intake")
def intake_session(payload: SessionIntakeRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    device, is_new_device = get_or_create_device(
        db,
        user_id=user.id,
        fingerprint=payload.device_fingerprint,
        device_name=payload.device_name,
        platform=payload.platform,
        browser=payload.browser,
    )

    anomalies = detect_session_anomalies(
        db,
        user_id=user.id,
        geo_country=payload.geo_country,
        login_hour=payload.login_hour,
    )

    recent_high_risks = (
        db.query(RiskEvent)
        .filter(RiskEvent.user_id == user.id, RiskEvent.final_score >= 50)
        .count()
    )

    breakdown = score_session(
        is_new_device=is_new_device,
        unseen_geo=anomalies["unseen_geo"],
        impossible_travel=anomalies["impossible_travel"],
        low_device_trust=device.trust_level != "trusted",
        suspicious_ip=payload.ip_reputation == "suspicious",
        failed_attempts=payload.failed_attempts,
        unusual_hour=anomalies["unusual_hour"],
        recent_high_risk_events=recent_high_risks,
    )

    status_value = (
        "active"
        if breakdown["recommended_action"] in {"allow", "flag"}
        else "challenged"
    )

    session_record = SessionRecord(
        id=new_id("ses"),
        user_id=user.id,
        device_id=device.id,
        ip_address=payload.ip_address,
        geo_country=payload.geo_country,
        geo_city=payload.geo_city,
        session_status=status_value,
        risk_score=breakdown["total_score"],
        anomaly_flags={**anomalies, "is_new_device": is_new_device},
    )
    db.add(session_record)
    db.flush()

    if breakdown["total_score"] >= 25:
        event = RiskEvent(
            id=new_id("risk"),
            user_id=user.id,
            session_id=session_record.id,
            event_type="session_anomaly",
            severity=breakdown["band"],
            raw_score=breakdown["total_score"],
            final_score=breakdown["total_score"],
            explanation=breakdown,
            recommended_action=breakdown["recommended_action"],
        )
        db.add(event)
        db.flush()
        create_alert_for_event(db, event=event)

    db.commit()

    return {
        "session_id": session_record.id,
        "risk": breakdown,
        "status": status_value,
    }


@router.get("", response_model=list[SessionResponse])
def list_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(SessionRecord)
        .filter(SessionRecord.user_id == current_user.id)
        .order_by(SessionRecord.login_at.desc())
        .all()
    )


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = (
        db.query(SessionRecord)
        .filter(
            SessionRecord.id == session_id,
            SessionRecord.user_id == current_user.id,
        )
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Session not found")
    return record