from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.risk_event import RiskEvent
from app.models.user import User
from app.schemas.risk_engine import RiskEngineRequest, RiskEngineResponse
from app.services.risk_alert_service import create_alert_for_event
from app.services.risk_engine import RiskEngineService
from app.services.utils import new_id

router = APIRouter()


@router.post("/analyze", response_model=RiskEngineResponse)
def analyze_risk(
    payload: RiskEngineRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RiskEngineResponse:

    if not payload.signals:
        raise HTTPException(status_code=400, detail="No signals provided")

    # Run risk engine
    result = RiskEngineService.analyze(payload)

    # Save each signal as a risk event
    created_events = []

    for signal in result.signals:
        event = RiskEvent(
            id=new_id("risk"),
            user_id=current_user.id,
            session_id=None,
            event_type=f"{signal.type}_risk",
            severity=signal.level,
            raw_score=signal.score,
            final_score=signal.score,
            explanation={
                "reasons": signal.reasons,
                "actions": [a.title for a in signal.recommended_actions],
            },
            recommended_action=signal.recommended_actions[0].title
            if signal.recommended_actions
            else "review",
        )

        db.add(event)
        db.flush()

        # Create alert for high/medium risks
        if signal.score >= 35:
            create_alert_for_event(db, event=event)

        created_events.append(event)

    db.commit()

    return result