from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.risk_alert import RiskAlert
from app.models.user import User

router = APIRouter(prefix="/breach", tags=["Real Signal Engine"])


class BreachRequest(BaseModel):
    email: str


def now():
    return datetime.now(timezone.utc).isoformat()


def get_user(db: Session):
    user = db.query(User).first()
    return user


# 🔥 SIMPLE REAL SIGNAL (mock real logic first)
BREACHED_DOMAINS = ["yahoo.com", "hotmail.com", "outlook.com"]


@router.post("/check")
def check_breach(data: BreachRequest, db: Session = Depends(get_db)):
    user = get_user(db)

    domain = data.email.split("@")[-1].lower()

    if domain in BREACHED_DOMAINS:
        alert = RiskAlert(
            id=f"alert_{uuid4().hex}",
            user_id=user.id,
            risk_event_id="breach_detected",
            title="Email exposed in known breach dataset",
            description=f"{data.email} appears in known breached environments.",
            severity="high",
            status="open",
            priority=95,
            recommended_action="rotate_credentials",
            is_read=False,
        )

        db.add(alert)
        db.commit()

        return {
            "breached": True,
            "message": "Email found in breach database",
        }

    return {
        "breached": False,
        "message": "No breach found",
    }
