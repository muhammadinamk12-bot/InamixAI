from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class PreventionAction(Base):
    __tablename__ = 'prevention_actions'

    id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    risk_event_id: Mapped[str | None] = mapped_column(ForeignKey('risk_events.id'), nullable=True)
    action_type: Mapped[str] = mapped_column(String(100))
    action_status: Mapped[str] = mapped_column(String(50), default='completed')
    triggered_by: Mapped[str] = mapped_column(String(100), default='system')
    notes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
