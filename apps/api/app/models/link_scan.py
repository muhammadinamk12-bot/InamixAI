from datetime import datetime
from sqlalchemy import DateTime, JSON, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class LinkScan(Base):
    __tablename__ = 'link_scans'

    id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str | None] = mapped_column(ForeignKey('users.id'), nullable=True)
    url: Mapped[str] = mapped_column(String(2048))
    normalized_url: Mapped[str] = mapped_column(String(2048))
    domain: Mapped[str] = mapped_column(String(255), index=True)
    scan_status: Mapped[str] = mapped_column(String(50), default='completed')
    risk_score: Mapped[int] = mapped_column(default=0)
    verdict: Mapped[str] = mapped_column(String(50), default='safe')
    reasons: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
