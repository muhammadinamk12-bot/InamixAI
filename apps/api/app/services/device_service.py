from datetime import datetime
from sqlalchemy.orm import Session

from app.models.device import Device
from app.services.utils import new_id


def get_or_create_device(
    db: Session,
    *,
    user_id: str,
    fingerprint: str,
    device_name: str,
    platform: str,
    browser: str,
) -> tuple[Device, bool]:
    existing = db.query(Device).filter(Device.user_id == user_id, Device.device_fingerprint == fingerprint).first()
    if existing:
        existing.last_seen_at = datetime.utcnow()
        existing.device_name = device_name
        existing.platform = platform
        existing.browser = browser
        return existing, False

    device = Device(
        id=new_id('dev'),
        user_id=user_id,
        device_fingerprint=fingerprint,
        device_name=device_name,
        platform=platform,
        browser=browser,
        trust_level='unknown',
    )
    db.add(device)
    return device, True
