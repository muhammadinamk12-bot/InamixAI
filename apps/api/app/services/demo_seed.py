from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.device import Device
from app.models.link_scan import LinkScan
from app.models.prevention_action import PreventionAction
from app.models.risk_event import RiskEvent
from app.models.session import SessionRecord
from app.models.user import User
from app.services.utils import new_id


def seed_demo_data(db: Session) -> None:
    existing = db.query(User).filter(User.email == 'demo@inamix.ai').first()
    if existing:
        return

    user = User(
        id=new_id('usr'),
        full_name='Demo User',
        email='demo@inamix.ai',
        password_hash=get_password_hash('demo1234'),
        phone='+920000000000',
        status='active',
    )
    db.add(user)
    db.flush()

    trusted_device = Device(
        id=new_id('dev'),
        user_id=user.id,
        device_fingerprint='macbook-demo-fp',
        device_name='MacBook Pro',
        platform='macOS',
        browser='Chrome',
        trust_level='trusted',
        first_seen_at=datetime.utcnow() - timedelta(days=12),
        last_seen_at=datetime.utcnow() - timedelta(hours=1),
    )
    new_device = Device(
        id=new_id('dev'),
        user_id=user.id,
        device_fingerprint='unknown-android-fp',
        device_name='Android Device',
        platform='Android',
        browser='Chrome',
        trust_level='unknown',
        first_seen_at=datetime.utcnow() - timedelta(hours=2),
        last_seen_at=datetime.utcnow() - timedelta(hours=2),
    )
    db.add_all([trusted_device, new_device])

    safe_session = SessionRecord(
        id=new_id('ses'),
        user_id=user.id,
        device_id=trusted_device.id,
        ip_address='192.168.1.10',
        geo_country='PK',
        geo_city='Abbottabad',
        login_at=datetime.utcnow() - timedelta(hours=1),
        last_activity_at=datetime.utcnow() - timedelta(minutes=10),
        session_status='active',
        risk_score=12,
        anomaly_flags={'is_new_device': False, 'unseen_geo': False},
    )
    risky_session = SessionRecord(
        id=new_id('ses'),
        user_id=user.id,
        device_id=new_device.id,
        ip_address='88.31.2.10',
        geo_country='DE',
        geo_city='Berlin',
        login_at=datetime.utcnow() - timedelta(hours=2),
        last_activity_at=datetime.utcnow() - timedelta(hours=2),
        session_status='challenged',
        risk_score=72,
        anomaly_flags={'is_new_device': True, 'unseen_geo': True, 'impossible_travel': True},
    )
    db.add_all([safe_session, risky_session])

    risk_event = RiskEvent(
        id=new_id('risk'),
        user_id=user.id,
        session_id=risky_session.id,
        event_type='suspicious_login',
        severity='high',
        raw_score=72,
        final_score=72,
        explanation={
            'factors': [
                {'name': 'new_device', 'points': 20},
                {'name': 'unseen_geo', 'points': 15},
                {'name': 'impossible_travel', 'points': 30},
                {'name': 'unusual_hour', 'points': 7},
            ],
            'human_explanation': 'The session was scored as high risk due to new device usage, new geography, and impossible travel patterns.',
        },
        recommended_action='challenge',
    )
    db.add(risk_event)

    db.add(
        PreventionAction(
            id=new_id('act'),
            user_id=user.id,
            risk_event_id=risk_event.id,
            action_type='challenge_session',
            action_status='completed',
            triggered_by='system',
            notes='Step-up verification triggered automatically.',
        )
    )

    db.add(
        LinkScan(
            id=new_id('scan'),
            user_id=user.id,
            url='http://paypal-login-check.top/verify',
            normalized_url='http://paypal-login-check.top/verify',
            domain='paypal-login-check.top',
            risk_score=70,
            verdict='dangerous',
            reasons={'items': ['Suspicious top-level domain detected.', 'Brand mismatch detected between URL path and domain.']},
        )
    )

    db.commit()
