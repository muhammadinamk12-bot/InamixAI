from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.risk_alert import RiskAlert
from app.models.user import User
from app.schemas.risk_alerts import RiskAlertResponse, RiskAlertUpdateRequest

router = APIRouter(prefix="/risk-alerts", tags=["risk-alerts"])


@router.get("", response_model=list[RiskAlertResponse])
def list_risk_alerts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(RiskAlert)
        .filter(RiskAlert.user_id == current_user.id)
        .order_by(RiskAlert.created_at.desc())
        .all()
    )


@router.patch("/{alert_id}", response_model=RiskAlertResponse)
def update_risk_alert(
    alert_id: str,
    payload: RiskAlertUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alert = (
        db.query(RiskAlert)
        .filter(RiskAlert.id == alert_id, RiskAlert.user_id == current_user.id)
        .first()
    )
    if not alert:
        raise HTTPException(status_code=404, detail="Risk alert not found")

    if payload.status is not None:
        alert.status = payload.status

    if payload.is_read is not None:
        alert.is_read = payload.is_read

    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert