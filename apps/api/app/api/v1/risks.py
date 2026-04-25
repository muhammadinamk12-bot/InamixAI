from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.risk_event import RiskEvent
from app.models.session import SessionRecord
from app.models.user import User
from app.schemas.risks import RiskEventResponse

router = APIRouter(prefix='/risks', tags=['risks'])


@router.get('/events', response_model=list[RiskEventResponse])
def list_risks(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(RiskEvent).filter(RiskEvent.user_id == current_user.id).order_by(RiskEvent.created_at.desc()).all()


@router.get('/events/{event_id}', response_model=RiskEventResponse)
def get_risk(event_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    event = db.query(RiskEvent).filter(RiskEvent.id == event_id, RiskEvent.user_id == current_user.id).first()
    if not event:
        raise HTTPException(status_code=404, detail='Risk event not found')
    return event


@router.post('/score-session')
def score_existing_session(session_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    session = db.query(SessionRecord).filter(SessionRecord.id == session_id, SessionRecord.user_id == current_user.id).first()
    if not session:
        raise HTTPException(status_code=404, detail='Session not found')
    return {'session_id': session.id, 'risk_score': session.risk_score, 'anomaly_flags': session.anomaly_flags}
