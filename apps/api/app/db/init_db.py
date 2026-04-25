from app.core.database import Base, engine

from app.models.user import User
from app.models.device import Device
from app.models.session import SessionRecord
from app.models.risk_alert import RiskAlert
from app.models.risk_event import RiskEvent
from app.models.prevention_action import PreventionAction
from app.models.audit_log import AuditLog
from app.models.identity_edge import IdentityEdge
from app.models.link_scan import LinkScan


def init_db():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database tables created successfully")