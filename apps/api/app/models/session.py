from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class SessionRecord(Base):
    __tablename__ = 'sessions'

    id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    device_id: Mapped[str | None] = mapped_column(ForeignKey('devices.id'), nullable=True)
    ip_address: Mapped[str] = mapped_column(String(100))
    geo_country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    geo_city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    login_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_activity_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    session_status: Mapped[str] = mapped_column(String(50), default='active')
    risk_score: Mapped[int] = mapped_column(default=0)
    anomaly_flags: Mapped[dict] = mapped_column(JSON, default=dict)

    user = relationship('User', back_populates='sessions')
    device = relationship('Device', back_populates='sessions')
