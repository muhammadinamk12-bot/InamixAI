from sqlalchemy.orm import Session

from app.models.prevention_action import PreventionAction
from app.models.user import User
from app.services.utils import new_id


def execute_action(db: Session, *, user: User, action_type: str, risk_event_id: str | None, notes: str | None, triggered_by: str = 'system') -> PreventionAction:
    if action_type == 'lock_account':
        user.is_locked = True
    if action_type == 'unlock_account':
        user.is_locked = False

    action = PreventionAction(
        id=new_id('act'),
        user_id=user.id,
        risk_event_id=risk_event_id,
        action_type=action_type,
        action_status='completed',
        triggered_by=triggered_by,
        notes=notes,
    )
    db.add(action)
    return action
