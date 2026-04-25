from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.device import Device
from app.models.user import User

router = APIRouter(prefix="/prevention", tags=["Trusted Device System"])


def now():
    return datetime.now(timezone.utc).isoformat()


# ✅ create default user if not exists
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


# ✅ seed devices
def seed_devices(db: Session):
    user = get_or_create_user(db)

    existing = db.query(Device).count()
    if existing > 0:
        return

    devices = [
        Device(
            id="dev_1",
            user_id=user.id,
            device_fingerprint="macbook_fp",
            device_name="Muhammad’s MacBook",
            platform="MacOS",
            browser="Safari",
            trust_level="unknown",
        ),
        Device(
            id="dev_2",
            user_id=user.id,
            device_fingerprint="iphone_fp",
            device_name="iPhone 14",
            platform="iOS",
            browser="Safari",
            trust_level="trusted",
        ),
        Device(
            id="dev_3",
            user_id=user.id,
            device_fingerprint="unknown_fp",
            device_name="Unknown Chrome Session",
            platform="Windows",
            browser="Chrome",
            trust_level="suspicious",
        ),
    ]

    db.add_all(devices)
    db.commit()


# ✅ GET devices
@router.get("/trusted-devices")
def get_devices(db: Session = Depends(get_db)):
    seed_devices(db)

    devices = db.query(Device).all()

    result = []

    for d in devices:
        risk_score = 90 if d.trust_level == "suspicious" else 25 if d.trust_level == "trusted" else 75

        result.append({
            "id": d.id,
            "name": d.device_name,
            "platform": d.platform,
            "browser": d.browser,
            "trusted": d.trust_level == "trusted",
            "risk_score": risk_score,
            "risk_status": "critical" if risk_score > 80 else "low",
        })

    return {
        "total_devices": len(result),
        "devices": result,
        "updated_at": now(),
    }


# ✅ TRUST device
@router.post("/trusted-devices/{device_id}/trust")
def trust_device(device_id: str, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    before = 90 if device.trust_level == "suspicious" else 70

    device.trust_level = "trusted"
    db.commit()
    db.refresh(device)

    return {
        "device_id": device.id,
        "device_trusted": True,
        "before_risk_score": before,
        "after_risk_score": 25,
        "message": "Device trusted successfully",
        "updated_at": now(),
    }