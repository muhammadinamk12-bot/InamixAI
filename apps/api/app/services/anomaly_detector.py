from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.models.session import SessionRecord


def detect_session_anomalies(db: Session, *, user_id: str, geo_country: str | None, login_hour: int | None) -> dict:
    recent_sessions = (
        db.query(SessionRecord)
        .filter(SessionRecord.user_id == user_id)
        .order_by(SessionRecord.login_at.desc())
        .limit(5)
        .all()
    )

    recent_countries = {session.geo_country for session in recent_sessions if session.geo_country}
    unseen_geo = bool(geo_country and recent_countries and geo_country not in recent_countries)

    unusual_hour = False
    if login_hour is not None and recent_sessions:
        typical_hours = [s.login_at.hour for s in recent_sessions]
        average = sum(typical_hours) / len(typical_hours)
        unusual_hour = abs(login_hour - average) >= 6

    impossible_travel = False
    if recent_sessions:
        last_session = recent_sessions[0]
        recent_time_gap = datetime.utcnow() - last_session.login_at
        impossible_travel = unseen_geo and recent_time_gap < timedelta(hours=3)

    return {
        'unseen_geo': unseen_geo,
        'unusual_hour': unusual_hour,
        'impossible_travel': impossible_travel,
    }
