from pathlib import Path
base = Path('/mnt/data/inamixai-wave1')
files = {}

def add(path, content):
    files[path] = content.strip('\n') + '\n'

add('README.md', r'''
# InamixAI Wave 1

InamixAI is a prevention-first Digital Identity Protection Layer. This monorepo contains a PyCharm-ready Wave 1 scaffold with:

- FastAPI backend
- Next.js frontend
- PostgreSQL + Redis via Docker Compose
- Rule-based risk engine
- Session anomaly detection
- Link scanner heuristics
- Prevention actions
- Seed/demo friendly dashboard

## Monorepo Structure

```text
inamixai-wave1/
  apps/
    api/
    web/
  docs/
  infra/
  docker-compose.yml
```

## Quick Start

### 1) Start infrastructure

```bash
docker compose up --build
```

### 2) Backend only (local)

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3) Frontend only (local)

```bash
cd apps/web
npm install
npm run dev
```

## Default URLs

- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Web: http://localhost:3000

## Wave 1 Modules Included

- Auth foundation
- Users, devices, sessions, risk events, link scans, prevention actions
- Rule-based risk scoring
- Session anomaly scoring
- Risk explanation payloads
- Scam link scanning heuristics
- Dashboard aggregation endpoints
- Clean frontend dashboard shell

## Notes

- This is a serious scaffold intended to be extended into a larger 4-wave system.
- Wave 1 uses relational graph-ready identity edges instead of forcing a graph database too early.
- Use PyCharm to open the project root `inamixai-wave1`.
''')

add('.gitignore', r'''
# Python
__pycache__/
*.pyc
.venv/
.pytest_cache/
.mypy_cache/

# Node
node_modules/
.next/
out/

# Env
.env
.env.local

# IDE
.idea/
.vscode/

# OS
.DS_Store
''')

add('docker-compose.yml', r'''
version: "3.9"

services:
  postgres:
    image: postgres:16-alpine
    container_name: inamixai_postgres
    environment:
      POSTGRES_DB: inamixai
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d inamixai"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: inamixai_redis
    ports:
      - "6379:6379"

  api:
    build:
      context: ./apps/api
      dockerfile: Dockerfile
    container_name: inamixai_api
    environment:
      DATABASE_URL: postgresql+psycopg://postgres:postgres@postgres:5432/inamixai
      REDIS_URL: redis://redis:6379/0
      SECRET_KEY: change-me-in-production
      ACCESS_TOKEN_EXPIRE_MINUTES: 1440
      CORS_ORIGINS: http://localhost:3000
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_started
    volumes:
      - ./apps/api:/app
    command: sh -c "python -m app.db.init_db && uvicorn app.main:app --host 0.0.0.0 --port 8000"

  web:
    build:
      context: ./apps/web
      dockerfile: Dockerfile
    container_name: inamixai_web
    environment:
      NEXT_PUBLIC_API_URL: http://localhost:8000
    ports:
      - "3000:3000"
    depends_on:
      - api
    volumes:
      - ./apps/web:/app
      - /app/node_modules

volumes:
  postgres_data:
''')

add('docs/wave1.md', r'''
# InamixAI Wave 1 Scope

## Product Promise
Wave 1 proves that InamixAI can detect identity risk in real time and trigger meaningful prevention decisions before account compromise succeeds.

## Included
- Device trust tracking
- Session intake and anomaly scoring
- Risk event generation with factor explanations
- Link scanning with verdicts and reasons
- Dashboard summaries for active risk, recent events, suspicious sessions, and prevention actions

## Out of Scope for Wave 1
- Advanced deepfake detection
- Federated identity network effects
- Full graph database infrastructure
- Mobile applications
- SDKs for third-party customers
''')

# Backend files
add('apps/api/Dockerfile', r'''
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
''')

add('apps/api/requirements.txt', r'''
fastapi==0.115.0
uvicorn[standard]==0.30.6
sqlalchemy==2.0.35
psycopg[binary]==3.2.1
pydantic==2.9.2
pydantic-settings==2.5.2
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
bcrypt==4.0.1
email-validator==2.2.0
python-multipart==0.0.9
structlog==24.4.0
httpx==0.27.2
redis==5.0.8
pytest==8.3.3
''')

add('apps/api/app/__init__.py', '')
add('apps/api/app/api/__init__.py', '')
add('apps/api/app/api/v1/__init__.py', '')
add('apps/api/app/models/__init__.py', r'''
from app.models.user import User
from app.models.device import Device
from app.models.session import SessionRecord
from app.models.risk_event import RiskEvent
from app.models.link_scan import LinkScan
from app.models.prevention_action import PreventionAction
from app.models.identity_edge import IdentityEdge
from app.models.audit_log import AuditLog
''')
add('apps/api/app/schemas/__init__.py', '')
add('apps/api/app/services/__init__.py', '')
add('apps/api/app/workers/__init__.py', '')

add('apps/api/app/core/config.py', r'''
from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    app_name: str = 'InamixAI API'
    debug: bool = True
    database_url: str = Field(default='sqlite:///./inamixai.db', alias='DATABASE_URL')
    redis_url: str = Field(default='redis://localhost:6379/0', alias='REDIS_URL')
    secret_key: str = Field(default='dev-secret-change-me', alias='SECRET_KEY')
    algorithm: str = 'HS256'
    access_token_expire_minutes: int = Field(default=1440, alias='ACCESS_TOKEN_EXPIRE_MINUTES')
    cors_origins: str = Field(default='http://localhost:3000', alias='CORS_ORIGINS')

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(',') if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
''')

add('apps/api/app/core/database.py', r'''
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import get_settings

settings = get_settings()
connect_args = {'check_same_thread': False} if settings.database_url.startswith('sqlite') else {}
engine = create_engine(settings.database_url, echo=False, future=True, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
''')

add('apps/api/app/core/security.py', r'''
from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings

settings = get_settings()
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password[:72], hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password[:72])


def create_access_token(subject: str, expires_delta: Optional[timedelta] = None) -> str:
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    to_encode = {'sub': subject, 'exp': expire}
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> Optional[str]:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload.get('sub')
    except JWTError:
        return None
''')

add('apps/api/app/core/logging.py', r'''
import logging
import structlog


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt='iso'),
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
    )
''')

add('apps/api/app/models/user.py', r'''
from datetime import datetime
from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    __tablename__ = 'users'

    id: Mapped[str] = mapped_column(String, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default='active')
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    devices = relationship('Device', back_populates='user', cascade='all, delete-orphan')
    sessions = relationship('SessionRecord', back_populates='user', cascade='all, delete-orphan')
    risks = relationship('RiskEvent', back_populates='user', cascade='all, delete-orphan')
''')

add('apps/api/app/models/device.py', r'''
from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Device(Base):
    __tablename__ = 'devices'

    id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    device_fingerprint: Mapped[str] = mapped_column(String(255), index=True)
    device_name: Mapped[str] = mapped_column(String(255))
    platform: Mapped[str] = mapped_column(String(100))
    browser: Mapped[str] = mapped_column(String(100))
    first_seen_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    trust_level: Mapped[str] = mapped_column(String(50), default='unknown')
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    user = relationship('User', back_populates='devices')
    sessions = relationship('SessionRecord', back_populates='device')
''')

add('apps/api/app/models/session.py', r'''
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
''')

add('apps/api/app/models/risk_event.py', r'''
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class RiskEvent(Base):
    __tablename__ = 'risk_events'

    id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    session_id: Mapped[str | None] = mapped_column(ForeignKey('sessions.id'), nullable=True)
    event_type: Mapped[str] = mapped_column(String(100))
    severity: Mapped[str] = mapped_column(String(50))
    raw_score: Mapped[int] = mapped_column(default=0)
    final_score: Mapped[int] = mapped_column(default=0)
    explanation: Mapped[dict] = mapped_column(JSON, default=dict)
    recommended_action: Mapped[str] = mapped_column(String(50), default='allow')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship('User', back_populates='risks')
''')

add('apps/api/app/models/link_scan.py', r'''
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
''')

add('apps/api/app/models/prevention_action.py', r'''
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
''')

add('apps/api/app/models/identity_edge.py', r'''
from datetime import datetime
from sqlalchemy import DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class IdentityEdge(Base):
    __tablename__ = 'identity_edges'

    id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    source_type: Mapped[str] = mapped_column(String(100))
    source_id: Mapped[str] = mapped_column(String(255))
    target_type: Mapped[str] = mapped_column(String(100))
    target_id: Mapped[str] = mapped_column(String(255))
    edge_type: Mapped[str] = mapped_column(String(100))
    confidence_score: Mapped[float] = mapped_column(Float, default=1.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
''')

add('apps/api/app/models/audit_log.py', r'''
from datetime import datetime
from sqlalchemy import DateTime, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AuditLog(Base):
    __tablename__ = 'audit_logs'

    id: Mapped[str] = mapped_column(String, primary_key=True)
    actor_type: Mapped[str] = mapped_column(String(100))
    actor_id: Mapped[str] = mapped_column(String(255))
    action: Mapped[str] = mapped_column(String(100))
    entity_type: Mapped[str] = mapped_column(String(100))
    entity_id: Mapped[str] = mapped_column(String(255))
    metadata: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
''')

# Schemas
add('apps/api/app/schemas/auth.py', r'''
from pydantic import BaseModel, EmailStr


class SignupRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    phone: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'
''')

add('apps/api/app/schemas/users.py', r'''
from datetime import datetime
from pydantic import BaseModel, EmailStr


class UserResponse(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    phone: str | None = None
    status: str
    is_locked: bool
    created_at: datetime

    model_config = {'from_attributes': True}
''')

add('apps/api/app/schemas/devices.py', r'''
from datetime import datetime
from pydantic import BaseModel


class DeviceResponse(BaseModel):
    id: str
    device_name: str
    platform: str
    browser: str
    trust_level: str
    first_seen_at: datetime
    last_seen_at: datetime
    is_active: bool

    model_config = {'from_attributes': True}


class DeviceTrustRequest(BaseModel):
    trust_level: str
''')

add('apps/api/app/schemas/sessions.py', r'''
from datetime import datetime
from pydantic import BaseModel


class SessionIntakeRequest(BaseModel):
    email: str
    device_fingerprint: str
    device_name: str
    platform: str
    browser: str
    ip_address: str
    geo_country: str | None = None
    geo_city: str | None = None
    login_hour: int | None = None
    failed_attempts: int = 0
    ip_reputation: str = 'unknown'


class SessionResponse(BaseModel):
    id: str
    ip_address: str
    geo_country: str | None = None
    geo_city: str | None = None
    login_at: datetime
    last_activity_at: datetime
    session_status: str
    risk_score: int
    anomaly_flags: dict

    model_config = {'from_attributes': True}
''')

add('apps/api/app/schemas/risks.py', r'''
from datetime import datetime
from pydantic import BaseModel


class RiskScoreBreakdown(BaseModel):
    total_score: int
    band: str
    recommended_action: str
    factors: list[dict]
    human_explanation: str


class RiskEventResponse(BaseModel):
    id: str
    event_type: str
    severity: str
    raw_score: int
    final_score: int
    explanation: dict
    recommended_action: str
    created_at: datetime

    model_config = {'from_attributes': True}
''')

add('apps/api/app/schemas/links.py', r'''
from datetime import datetime
from pydantic import BaseModel, HttpUrl


class LinkScanRequest(BaseModel):
    url: str
    email: str | None = None


class LinkScanResponse(BaseModel):
    id: str
    url: str
    normalized_url: str
    domain: str
    risk_score: int
    verdict: str
    reasons: dict
    created_at: datetime

    model_config = {'from_attributes': True}
''')

add('apps/api/app/schemas/actions.py', r'''
from datetime import datetime
from pydantic import BaseModel


class ActionRequest(BaseModel):
    email: str
    risk_event_id: str | None = None
    notes: str | None = None


class PreventionActionResponse(BaseModel):
    id: str
    action_type: str
    action_status: str
    triggered_by: str
    notes: str | None = None
    created_at: datetime

    model_config = {'from_attributes': True}
''')

add('apps/api/app/schemas/dashboard.py', r'''
from pydantic import BaseModel


class DashboardOverview(BaseModel):
    active_risk_score: int
    active_risk_band: str
    suspicious_sessions: int
    trusted_devices: int
    recent_actions: int
    recent_link_scans: int
    event_timeline: list[dict]
    top_risks: list[dict]
''')

# Services
add('apps/api/app/services/utils.py', r'''
import uuid


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:16]}"
''')

add('apps/api/app/services/device_service.py', r'''
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.device import Device
from app.services.utils import new_id


def get_or_create_device(
    db: Session,
    *,
    user_id: str,
    fingerprint: str,
    device_name: str,
    platform: str,
    browser: str,
) -> tuple[Device, bool]:
    existing = db.query(Device).filter(Device.user_id == user_id, Device.device_fingerprint == fingerprint).first()
    if existing:
        existing.last_seen_at = datetime.utcnow()
        existing.device_name = device_name
        existing.platform = platform
        existing.browser = browser
        return existing, False

    device = Device(
        id=new_id('dev'),
        user_id=user_id,
        device_fingerprint=fingerprint,
        device_name=device_name,
        platform=platform,
        browser=browser,
        trust_level='unknown',
    )
    db.add(device)
    return device, True
''')

add('apps/api/app/services/risk_engine.py', r'''
from dataclasses import dataclass


@dataclass
class ScoreFactor:
    name: str
    points: int
    reason: str


def classify_band(score: int) -> str:
    if score >= 75:
        return 'critical'
    if score >= 50:
        return 'high'
    if score >= 25:
        return 'medium'
    return 'low'


def recommend_action(score: int) -> str:
    if score >= 75:
        return 'block'
    if score >= 50:
        return 'challenge'
    if score >= 25:
        return 'flag'
    return 'allow'


def human_explanation(factors: list[ScoreFactor], score: int) -> str:
    if not factors:
        return 'The session closely matches the known user pattern and no strong threat signals were detected.'
    joined = '; '.join(f.reason for f in factors)
    return f'The session was scored at {score} because {joined}.'


def score_session(*, is_new_device: bool, unseen_geo: bool, impossible_travel: bool, low_device_trust: bool,
                  suspicious_ip: bool, failed_attempts: int, unusual_hour: bool, recent_high_risk_events: int) -> dict:
    factors: list[ScoreFactor] = []

    if is_new_device:
        factors.append(ScoreFactor('new_device', 20, 'the device fingerprint has not been seen before'))
    if unseen_geo:
        factors.append(ScoreFactor('unseen_geo', 15, 'the login comes from a new geography'))
    if impossible_travel:
        factors.append(ScoreFactor('impossible_travel', 30, 'the travel pattern is impossible based on recent activity'))
    if low_device_trust:
        factors.append(ScoreFactor('low_device_trust', 20, 'the device has not yet earned trust'))
    if suspicious_ip:
        factors.append(ScoreFactor('suspicious_ip', 25, 'the IP reputation appears suspicious'))
    if failed_attempts >= 3:
        factors.append(ScoreFactor('failed_attempts', 15, 'multiple failed attempts happened before success'))
    if unusual_hour:
        factors.append(ScoreFactor('unusual_hour', 10, 'the session occurred outside the normal time window'))
    if recent_high_risk_events > 0:
        bonus = min(20, recent_high_risk_events * 5)
        factors.append(ScoreFactor('risk_history', bonus, 'the account has recent elevated risk history'))

    total_score = max(0, min(100, sum(item.points for item in factors)))
    band = classify_band(total_score)
    action = recommend_action(total_score)
    return {
        'total_score': total_score,
        'band': band,
        'recommended_action': action,
        'factors': [{'name': f.name, 'points': f.points, 'reason': f.reason} for f in factors],
        'human_explanation': human_explanation(factors, total_score),
    }
''')

add('apps/api/app/services/anomaly_detector.py', r'''
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.models.session import SessionRecord


def detect_session_anomalies(db: Session, *, user_id: str, geo_country: str | None, login_hour: int | None) -> dict:
    recent_sessions = (
        db.query(SessionRecord)
        .filter(SessionRecord.user_id == user_id)
        .order_by(SessionRecord.login_at.desc())
        .limit(5)
        .all()
    )

    recent_countries = {session.geo_country for session in recent_sessions if session.geo_country}
    unseen_geo = bool(geo_country and recent_countries and geo_country not in recent_countries)

    unusual_hour = False
    if login_hour is not None and recent_sessions:
        typical_hours = [s.login_at.hour for s in recent_sessions]
        average = sum(typical_hours) / len(typical_hours)
        unusual_hour = abs(login_hour - average) >= 6

    impossible_travel = False
    if recent_sessions:
        last_session = recent_sessions[0]
        recent_time_gap = datetime.utcnow() - last_session.login_at
        impossible_travel = unseen_geo and recent_time_gap < timedelta(hours=3)

    return {
        'unseen_geo': unseen_geo,
        'unusual_hour': unusual_hour,
        'impossible_travel': impossible_travel,
    }
''')

add('apps/api/app/services/link_analyzer.py', r'''
from urllib.parse import urlparse

SUSPICIOUS_TLDS = {'.zip', '.click', '.top', '.loan', '.gq'}
KNOWN_BRANDS = ['paypal', 'google', 'apple', 'microsoft', 'bank', 'netflix']
SHORTENERS = ['bit.ly', 'tinyurl.com', 't.co', 'rb.gy']
KEYWORDS = ['verify', 'urgent', 'login', 'security-check', 'wallet', 'reset-password']


def normalize_url(url: str) -> str:
    text = url.strip()
    if not text.startswith(('http://', 'https://')):
        text = f'https://{text}'
    return text


def analyze_link(url: str) -> dict:
    normalized = normalize_url(url)
    parsed = urlparse(normalized)
    domain = parsed.netloc.lower()
    path = (parsed.path or '').lower()

    reasons = []
    score = 0

    if any(domain.endswith(tld) for tld in SUSPICIOUS_TLDS):
        score += 25
        reasons.append('Suspicious top-level domain detected.')

    if any(shortener == domain for shortener in SHORTENERS):
        score += 20
        reasons.append('Shortened link detected, destination is obscured.')

    if any(keyword in path for keyword in KEYWORDS):
        score += 15
        reasons.append('Path contains urgency or credential-related terms.')

    if any(brand in path and brand not in domain for brand in KNOWN_BRANDS):
        score += 20
        reasons.append('Brand mismatch detected between URL path and domain.')

    if domain.count('-') >= 2:
        score += 10
        reasons.append('Domain uses excessive hyphenation, a common scam pattern.')

    if len(domain) > 35:
        score += 10
        reasons.append('Domain length is unusually long.')

    verdict = 'safe'
    if score >= 60:
        verdict = 'dangerous'
    elif score >= 25:
        verdict = 'suspicious'

    return {
        'normalized_url': normalized,
        'domain': domain,
        'risk_score': min(score, 100),
        'verdict': verdict,
        'reasons': {'items': reasons},
    }
''')

add('apps/api/app/services/prevention_engine.py', r'''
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
''')

add('apps/api/app/services/dashboard_service.py', r'''
from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app.models.device import Device
from app.models.link_scan import LinkScan
from app.models.prevention_action import PreventionAction
from app.models.risk_event import RiskEvent
from app.models.session import SessionRecord
from app.services.risk_engine import classify_band


def build_overview(db: Session, *, user_id: str) -> dict:
    latest_risk = db.query(RiskEvent).filter(RiskEvent.user_id == user_id).order_by(desc(RiskEvent.created_at)).first()
    suspicious_sessions = db.query(SessionRecord).filter(SessionRecord.user_id == user_id, SessionRecord.risk_score >= 50).count()
    trusted_devices = db.query(Device).filter(Device.user_id == user_id, Device.trust_level == 'trusted').count()
    recent_actions = db.query(PreventionAction).filter(PreventionAction.user_id == user_id).count()
    recent_link_scans = db.query(LinkScan).filter(LinkScan.user_id == user_id).count()

    recent_events = (
        db.query(RiskEvent)
        .filter(RiskEvent.user_id == user_id)
        .order_by(desc(RiskEvent.created_at))
        .limit(8)
        .all()
    )
    timeline = [
        {
            'id': event.id,
            'label': event.event_type,
            'severity': event.severity,
            'score': event.final_score,
            'recommended_action': event.recommended_action,
            'created_at': event.created_at.isoformat(),
        }
        for event in recent_events
    ]

    counts = (
        db.query(RiskEvent.severity, func.count(RiskEvent.id))
        .filter(RiskEvent.user_id == user_id)
        .group_by(RiskEvent.severity)
        .all()
    )
    top_risks = [{'severity': severity, 'count': count} for severity, count in counts]

    active_risk = latest_risk.final_score if latest_risk else 0
    return {
        'active_risk_score': active_risk,
        'active_risk_band': classify_band(active_risk),
        'suspicious_sessions': suspicious_sessions,
        'trusted_devices': trusted_devices,
        'recent_actions': recent_actions,
        'recent_link_scans': recent_link_scans,
        'event_timeline': timeline,
        'top_risks': top_risks,
    }
''')

add('apps/api/app/services/demo_seed.py', r'''
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.device import Device
from app.models.link_scan import LinkScan
from app.models.prevention_action import PreventionAction
from app.models.risk_event import RiskEvent
from app.models.session import SessionRecord
from app.models.user import User
from app.services.utils import new_id


def seed_demo_data(db: Session) -> None:
    existing = db.query(User).filter(User.email == 'demo@inamix.ai').first()
    if existing:
        return

    user = User(
        id=new_id('usr'),
        full_name='Demo User',
        email='demo@inamix.ai',
        password_hash=get_password_hash('demo1234'),
        phone='+920000000000',
        status='active',
    )
    db.add(user)
    db.flush()

    trusted_device = Device(
        id=new_id('dev'),
        user_id=user.id,
        device_fingerprint='macbook-demo-fp',
        device_name='MacBook Pro',
        platform='macOS',
        browser='Chrome',
        trust_level='trusted',
        first_seen_at=datetime.utcnow() - timedelta(days=12),
        last_seen_at=datetime.utcnow() - timedelta(hours=1),
    )
    new_device = Device(
        id=new_id('dev'),
        user_id=user.id,
        device_fingerprint='unknown-android-fp',
        device_name='Android Device',
        platform='Android',
        browser='Chrome',
        trust_level='unknown',
        first_seen_at=datetime.utcnow() - timedelta(hours=2),
        last_seen_at=datetime.utcnow() - timedelta(hours=2),
    )
    db.add_all([trusted_device, new_device])

    safe_session = SessionRecord(
        id=new_id('ses'),
        user_id=user.id,
        device_id=trusted_device.id,
        ip_address='192.168.1.10',
        geo_country='PK',
        geo_city='Abbottabad',
        login_at=datetime.utcnow() - timedelta(hours=1),
        last_activity_at=datetime.utcnow() - timedelta(minutes=10),
        session_status='active',
        risk_score=12,
        anomaly_flags={'is_new_device': False, 'unseen_geo': False},
    )
    risky_session = SessionRecord(
        id=new_id('ses'),
        user_id=user.id,
        device_id=new_device.id,
        ip_address='88.31.2.10',
        geo_country='DE',
        geo_city='Berlin',
        login_at=datetime.utcnow() - timedelta(hours=2),
        last_activity_at=datetime.utcnow() - timedelta(hours=2),
        session_status='challenged',
        risk_score=72,
        anomaly_flags={'is_new_device': True, 'unseen_geo': True, 'impossible_travel': True},
    )
    db.add_all([safe_session, risky_session])

    risk_event = RiskEvent(
        id=new_id('risk'),
        user_id=user.id,
        session_id=risky_session.id,
        event_type='suspicious_login',
        severity='high',
        raw_score=72,
        final_score=72,
        explanation={
            'factors': [
                {'name': 'new_device', 'points': 20},
                {'name': 'unseen_geo', 'points': 15},
                {'name': 'impossible_travel', 'points': 30},
                {'name': 'unusual_hour', 'points': 7},
            ],
            'human_explanation': 'The session was scored as high risk due to new device usage, new geography, and impossible travel patterns.',
        },
        recommended_action='challenge',
    )
    db.add(risk_event)

    db.add(
        PreventionAction(
            id=new_id('act'),
            user_id=user.id,
            risk_event_id=risk_event.id,
            action_type='challenge_session',
            action_status='completed',
            triggered_by='system',
            notes='Step-up verification triggered automatically.',
        )
    )

    db.add(
        LinkScan(
            id=new_id('scan'),
            user_id=user.id,
            url='http://paypal-login-check.top/verify',
            normalized_url='http://paypal-login-check.top/verify',
            domain='paypal-login-check.top',
            risk_score=70,
            verdict='dangerous',
            reasons={'items': ['Suspicious top-level domain detected.', 'Brand mismatch detected between URL path and domain.']},
        )
    )

    db.commit()
''')

# DB init
add('apps/api/app/db/init_db.py', r'''
from app.core.database import Base, engine, SessionLocal
from app.models import *  # noqa: F401,F403
from app.services.demo_seed import seed_demo_data


def main() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_demo_data(db)


if __name__ == '__main__':
    main()
''')

# API dependencies and routes
add('apps/api/app/api/deps.py', r'''
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Authentication required')

    user_id = decode_access_token(credentials.credentials)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid token')

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='User not found')
    return user
''')

add('apps/api/app/api/v1/auth.py', r'''
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.user import User
from app.schemas.auth import LoginRequest, SignupRequest, TokenResponse
from app.schemas.users import UserResponse
from app.services.utils import new_id
from app.api.deps import get_current_user

router = APIRouter(prefix='/auth', tags=['auth'])


@router.post('/signup', response_model=TokenResponse)
def signup(payload: SignupRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail='Email already registered')

    user = User(
        id=new_id('usr'),
        full_name=payload.full_name,
        email=payload.email.lower(),
        password_hash=get_password_hash(payload.password),
        phone=payload.phone,
        status='active',
    )
    db.add(user)
    db.commit()
    token = create_access_token(user.id)
    return TokenResponse(access_token=token)


@router.post('/login', response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid credentials')
    if user.is_locked:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Account is locked')
    return TokenResponse(access_token=create_access_token(user.id))


@router.get('/me', response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return current_user
''')

add('apps/api/app/api/v1/devices.py', r'''
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.device import Device
from app.models.user import User
from app.schemas.devices import DeviceResponse, DeviceTrustRequest

router = APIRouter(prefix='/devices', tags=['devices'])


@router.get('', response_model=list[DeviceResponse])
def list_devices(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Device).filter(Device.user_id == current_user.id).order_by(Device.last_seen_at.desc()).all()


@router.post('/{device_id}/trust', response_model=DeviceResponse)
def trust_device(device_id: str, payload: DeviceTrustRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id, Device.user_id == current_user.id).first()
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')
    device.trust_level = payload.trust_level
    db.commit()
    db.refresh(device)
    return device


@router.post('/{device_id}/revoke', response_model=DeviceResponse)
def revoke_device(device_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id, Device.user_id == current_user.id).first()
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')
    device.is_active = False
    device.trust_level = 'revoked'
    db.commit()
    db.refresh(device)
    return device
''')

add('apps/api/app/api/v1/sessions.py', r'''
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.risk_event import RiskEvent
from app.models.session import SessionRecord
from app.models.user import User
from app.schemas.risks import RiskScoreBreakdown
from app.schemas.sessions import SessionIntakeRequest, SessionResponse
from app.services.anomaly_detector import detect_session_anomalies
from app.services.device_service import get_or_create_device
from app.services.risk_engine import score_session
from app.services.utils import new_id

router = APIRouter(prefix='/sessions', tags=['sessions'])


@router.post('/intake')
def intake_session(payload: SessionIntakeRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user:
        raise HTTPException(status_code=404, detail='User not found')

    device, is_new_device = get_or_create_device(
        db,
        user_id=user.id,
        fingerprint=payload.device_fingerprint,
        device_name=payload.device_name,
        platform=payload.platform,
        browser=payload.browser,
    )

    anomalies = detect_session_anomalies(db, user_id=user.id, geo_country=payload.geo_country, login_hour=payload.login_hour)
    recent_high_risks = db.query(RiskEvent).filter(RiskEvent.user_id == user.id, RiskEvent.final_score >= 50).count()
    breakdown = score_session(
        is_new_device=is_new_device,
        unseen_geo=anomalies['unseen_geo'],
        impossible_travel=anomalies['impossible_travel'],
        low_device_trust=device.trust_level != 'trusted',
        suspicious_ip=payload.ip_reputation == 'suspicious',
        failed_attempts=payload.failed_attempts,
        unusual_hour=anomalies['unusual_hour'],
        recent_high_risk_events=recent_high_risks,
    )

    status_value = 'active' if breakdown['recommended_action'] in {'allow', 'flag'} else 'challenged'
    session_record = SessionRecord(
        id=new_id('ses'),
        user_id=user.id,
        device_id=device.id,
        ip_address=payload.ip_address,
        geo_country=payload.geo_country,
        geo_city=payload.geo_city,
        session_status=status_value,
        risk_score=breakdown['total_score'],
        anomaly_flags={**anomalies, 'is_new_device': is_new_device},
    )
    db.add(session_record)
    db.flush()

    if breakdown['total_score'] >= 25:
        event = RiskEvent(
            id=new_id('risk'),
            user_id=user.id,
            session_id=session_record.id,
            event_type='session_anomaly',
            severity=breakdown['band'],
            raw_score=breakdown['total_score'],
            final_score=breakdown['total_score'],
            explanation=breakdown,
            recommended_action=breakdown['recommended_action'],
        )
        db.add(event)

    db.commit()
    return {'session_id': session_record.id, 'risk': breakdown, 'status': status_value}


@router.get('', response_model=list[SessionResponse])
def list_sessions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(SessionRecord).filter(SessionRecord.user_id == current_user.id).order_by(SessionRecord.login_at.desc()).all()


@router.get('/{session_id}', response_model=SessionResponse)
def get_session(session_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    record = db.query(SessionRecord).filter(SessionRecord.id == session_id, SessionRecord.user_id == current_user.id).first()
    if not record:
        raise HTTPException(status_code=404, detail='Session not found')
    return record
''')

add('apps/api/app/api/v1/risks.py', r'''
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
''')

add('apps/api/app/api/v1/links.py', r'''
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.link_scan import LinkScan
from app.models.user import User
from app.schemas.links import LinkScanRequest, LinkScanResponse
from app.services.link_analyzer import analyze_link
from app.services.utils import new_id

router = APIRouter(prefix='/links', tags=['links'])


@router.post('/scan', response_model=LinkScanResponse)
def scan_link(payload: LinkScanRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    analysis = analyze_link(payload.url)
    scan = LinkScan(
        id=new_id('scan'),
        user_id=current_user.id,
        url=payload.url,
        normalized_url=analysis['normalized_url'],
        domain=analysis['domain'],
        risk_score=analysis['risk_score'],
        verdict=analysis['verdict'],
        reasons=analysis['reasons'],
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    return scan


@router.get('/scans', response_model=list[LinkScanResponse])
def list_scans(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(LinkScan).filter(LinkScan.user_id == current_user.id).order_by(LinkScan.created_at.desc()).all()
''')

add('apps/api/app/api/v1/actions.py', r'''
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.actions import ActionRequest, PreventionActionResponse
from app.services.prevention_engine import execute_action

router = APIRouter(prefix='/actions', tags=['actions'])


@router.post('/lock-account', response_model=PreventionActionResponse)
def lock_account(payload: ActionRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    action = execute_action(db, user=current_user, action_type='lock_account', risk_event_id=payload.risk_event_id, notes=payload.notes, triggered_by='user')
    db.commit()
    db.refresh(action)
    return action


@router.post('/unlock-account', response_model=PreventionActionResponse)
def unlock_account(payload: ActionRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    action = execute_action(db, user=current_user, action_type='unlock_account', risk_event_id=payload.risk_event_id, notes=payload.notes, triggered_by='user')
    db.commit()
    db.refresh(action)
    return action


@router.post('/verify-step-up', response_model=PreventionActionResponse)
def verify_step_up(payload: ActionRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    action = execute_action(db, user=current_user, action_type='verify_step_up', risk_event_id=payload.risk_event_id, notes=payload.notes, triggered_by='user')
    db.commit()
    db.refresh(action)
    return action
''')

add('apps/api/app/api/v1/dashboard.py', r'''
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.dashboard import DashboardOverview
from app.services.dashboard_service import build_overview

router = APIRouter(prefix='/dashboard', tags=['dashboard'])


@router.get('/overview', response_model=DashboardOverview)
def overview(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return build_overview(db, user_id=current_user.id)
''')

add('apps/api/app/main.py', r'''
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import actions, auth, dashboard, devices, links, risks, sessions
from app.core.config import get_settings
from app.core.logging import configure_logging

settings = get_settings()
configure_logging()
app = FastAPI(title=settings.app_name, version='0.1.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(auth.router, prefix='/api/v1')
app.include_router(devices.router, prefix='/api/v1')
app.include_router(sessions.router, prefix='/api/v1')
app.include_router(risks.router, prefix='/api/v1')
app.include_router(links.router, prefix='/api/v1')
app.include_router(actions.router, prefix='/api/v1')
app.include_router(dashboard.router, prefix='/api/v1')


@app.get('/')
def root():
    return {'name': 'InamixAI API', 'status': 'ok', 'mode': 'wave1'}
''')

add('apps/api/tests/test_risk_engine.py', r'''
from app.services.risk_engine import score_session


def test_high_risk_scoring():
    result = score_session(
        is_new_device=True,
        unseen_geo=True,
        impossible_travel=True,
        low_device_trust=True,
        suspicious_ip=True,
        failed_attempts=4,
        unusual_hour=True,
        recent_high_risk_events=2,
    )
    assert result['total_score'] >= 75
    assert result['recommended_action'] == 'block'
''')

# Frontend files
add('apps/web/Dockerfile', r'''
FROM node:20-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install
COPY . .
EXPOSE 3000
CMD ["npm", "run", "dev"]
''')

add('apps/web/package.json', r'''
{
  "name": "inamixai-web",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  },
  "dependencies": {
    "next": "14.2.15",
    "react": "18.3.1",
    "react-dom": "18.3.1",
    "lucide-react": "^0.453.0",
    "recharts": "^2.12.7"
  },
  "devDependencies": {
    "@types/node": "20.16.11",
    "@types/react": "18.3.11",
    "@types/react-dom": "18.3.1",
    "autoprefixer": "10.4.20",
    "postcss": "8.4.47",
    "tailwindcss": "3.4.13",
    "typescript": "5.6.2"
  }
}
''')

add('apps/web/tsconfig.json', r'''
{
  "compilerOptions": {
    "target": "ES2017",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": false,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "baseUrl": ".",
    "paths": {
      "@/*": ["./src/*"]
    }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx"],
  "exclude": ["node_modules"]
}
''')

add('apps/web/next-env.d.ts', '/// <reference types="next" />\n/// <reference types="next/image-types/global" />\n')
add('apps/web/next.config.js', r'''
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
};

module.exports = nextConfig;
''')

add('apps/web/postcss.config.js', r'''
module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};
''')

add('apps/web/tailwind.config.ts', r'''
import type { Config } from 'tailwindcss';

const config: Config = {
  content: ['./src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#0f172a',
        surface: '#f8fafc',
        line: '#e2e8f0',
      },
      boxShadow: {
        soft: '0 8px 30px rgba(15, 23, 42, 0.06)',
      },
    },
  },
  plugins: [],
};

export default config;
''')

add('apps/web/src/app/globals.css', r'''
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  color-scheme: light;
}

body {
  @apply bg-slate-50 text-slate-900;
  font-family: Arial, Helvetica, sans-serif;
}

.card {
  @apply rounded-3xl border border-slate-200 bg-white shadow-soft;
}

.badge {
  @apply inline-flex items-center rounded-full px-3 py-1 text-xs font-medium;
}
''')

add('apps/web/src/lib/types.ts', r'''
export type DashboardOverview = {
  active_risk_score: number;
  active_risk_band: string;
  suspicious_sessions: number;
  trusted_devices: number;
  recent_actions: number;
  recent_link_scans: number;
  event_timeline: Array<{
    id: string;
    label: string;
    severity: string;
    score: number;
    recommended_action: string;
    created_at: string;
  }>;
  top_risks: Array<{ severity: string; count: number }>;
};

export type Device = {
  id: string;
  device_name: string;
  platform: string;
  browser: string;
  trust_level: string;
  first_seen_at: string;
  last_seen_at: string;
  is_active: boolean;
};

export type SessionRecord = {
  id: string;
  ip_address: string;
  geo_country: string | null;
  geo_city: string | null;
  login_at: string;
  last_activity_at: string;
  session_status: string;
  risk_score: number;
  anomaly_flags: Record<string, boolean>;
};

export type RiskEvent = {
  id: string;
  event_type: string;
  severity: string;
  raw_score: number;
  final_score: number;
  explanation: {
    human_explanation?: string;
    factors?: Array<{ name: string; points: number; reason?: string }>;
  };
  recommended_action: string;
  created_at: string;
};

export type LinkScan = {
  id: string;
  url: string;
  normalized_url: string;
  domain: string;
  risk_score: number;
  verdict: string;
  reasons: { items: string[] };
  created_at: string;
};
''')

add('apps/web/src/lib/demo.ts', r'''
import { DashboardOverview, Device, LinkScan, RiskEvent, SessionRecord } from './types';

export const demoOverview: DashboardOverview = {
  active_risk_score: 72,
  active_risk_band: 'high',
  suspicious_sessions: 1,
  trusted_devices: 1,
  recent_actions: 1,
  recent_link_scans: 1,
  event_timeline: [
    {
      id: 'risk_1',
      label: 'Suspicious login',
      severity: 'high',
      score: 72,
      recommended_action: 'challenge',
      created_at: new Date().toISOString(),
    },
    {
      id: 'risk_2',
      label: 'Dangerous link scanned',
      severity: 'medium',
      score: 58,
      recommended_action: 'block',
      created_at: new Date(Date.now() - 1000 * 60 * 30).toISOString(),
    },
  ],
  top_risks: [
    { severity: 'high', count: 3 },
    { severity: 'medium', count: 4 },
    { severity: 'low', count: 8 },
  ],
};

export const demoDevices: Device[] = [
  {
    id: 'dev_1',
    device_name: 'MacBook Pro',
    platform: 'macOS',
    browser: 'Chrome',
    trust_level: 'trusted',
    first_seen_at: new Date(Date.now() - 1000 * 60 * 60 * 24 * 12).toISOString(),
    last_seen_at: new Date(Date.now() - 1000 * 60 * 10).toISOString(),
    is_active: true,
  },
  {
    id: 'dev_2',
    device_name: 'Android Device',
    platform: 'Android',
    browser: 'Chrome',
    trust_level: 'unknown',
    first_seen_at: new Date(Date.now() - 1000 * 60 * 60 * 2).toISOString(),
    last_seen_at: new Date(Date.now() - 1000 * 60 * 60 * 2).toISOString(),
    is_active: true,
  },
];

export const demoSessions: SessionRecord[] = [
  {
    id: 'ses_1',
    ip_address: '192.168.1.10',
    geo_country: 'PK',
    geo_city: 'Abbottabad',
    login_at: new Date(Date.now() - 1000 * 60 * 60).toISOString(),
    last_activity_at: new Date(Date.now() - 1000 * 60 * 10).toISOString(),
    session_status: 'active',
    risk_score: 12,
    anomaly_flags: { is_new_device: false, unseen_geo: false },
  },
  {
    id: 'ses_2',
    ip_address: '88.31.2.10',
    geo_country: 'DE',
    geo_city: 'Berlin',
    login_at: new Date(Date.now() - 1000 * 60 * 60 * 2).toISOString(),
    last_activity_at: new Date(Date.now() - 1000 * 60 * 60 * 2).toISOString(),
    session_status: 'challenged',
    risk_score: 72,
    anomaly_flags: { is_new_device: true, unseen_geo: true, impossible_travel: true },
  },
];

export const demoRiskEvents: RiskEvent[] = [
  {
    id: 'risk_1',
    event_type: 'suspicious_login',
    severity: 'high',
    raw_score: 72,
    final_score: 72,
    explanation: {
      human_explanation: 'The session was scored as high risk due to new device usage, new geography, and impossible travel patterns.',
      factors: [
        { name: 'new_device', points: 20 },
        { name: 'unseen_geo', points: 15 },
        { name: 'impossible_travel', points: 30 },
      ],
    },
    recommended_action: 'challenge',
    created_at: new Date().toISOString(),
  },
];

export const demoScans: LinkScan[] = [
  {
    id: 'scan_1',
    url: 'http://paypal-login-check.top/verify',
    normalized_url: 'http://paypal-login-check.top/verify',
    domain: 'paypal-login-check.top',
    risk_score: 70,
    verdict: 'dangerous',
    reasons: { items: ['Suspicious top-level domain detected.', 'Brand mismatch detected between URL path and domain.'] },
    created_at: new Date().toISOString(),
  },
];
''')

add('apps/web/src/lib/api.ts', r'''
import { demoDevices, demoOverview, demoRiskEvents, demoScans, demoSessions } from './demo';
import { DashboardOverview, Device, LinkScan, RiskEvent, SessionRecord } from './types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const DEMO_TOKEN = 'demo-token';

async function request<T>(path: string): Promise<T> {
  try {
    const response = await fetch(`${API_URL}${path}`, {
      headers: {
        Authorization: `Bearer ${DEMO_TOKEN}`,
      },
      cache: 'no-store',
    });

    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }

    return response.json();
  } catch {
    return fallback(path) as T;
  }
}

function fallback(path: string) {
  if (path.includes('/dashboard/overview')) return demoOverview;
  if (path.includes('/devices')) return demoDevices;
  if (path.includes('/sessions')) return demoSessions;
  if (path.includes('/risks/events')) return demoRiskEvents;
  if (path.includes('/links/scans')) return demoScans;
  return null;
}

export const api = {
  overview: (): Promise<DashboardOverview> => request('/api/v1/dashboard/overview'),
  devices: (): Promise<Device[]> => request('/api/v1/devices'),
  sessions: (): Promise<SessionRecord[]> => request('/api/v1/sessions'),
  risks: (): Promise<RiskEvent[]> => request('/api/v1/risks/events'),
  scans: (): Promise<LinkScan[]> => request('/api/v1/links/scans'),
};
''')

add('apps/web/src/components/layout/sidebar.tsx', r'''
import Link from 'next/link';
import { ShieldCheck, Radar, Link2, Laptop, BellRing } from 'lucide-react';

const items = [
  { href: '/dashboard', label: 'Overview', icon: ShieldCheck },
  { href: '/dashboard/sessions', label: 'Sessions', icon: Radar },
  { href: '/dashboard/scans', label: 'Scans', icon: Link2 },
  { href: '/dashboard/devices', label: 'Devices', icon: Laptop },
  { href: '/dashboard/actions', label: 'Actions', icon: BellRing },
];

export function Sidebar() {
  return (
    <aside className="card flex min-h-[720px] w-full max-w-[260px] flex-col p-5">
      <div className="mb-8">
        <div className="text-xs font-semibold uppercase tracking-[0.25em] text-slate-400">InamixAI</div>
        <h1 className="mt-3 text-2xl font-semibold text-slate-900">Prevention Engine</h1>
        <p className="mt-2 text-sm text-slate-500">Identity defense built for prevention, not passive alerts.</p>
      </div>

      <nav className="space-y-2">
        {items.map((item) => {
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className="flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-medium text-slate-600 transition hover:bg-slate-50 hover:text-slate-900"
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="mt-auto rounded-3xl bg-slate-950 p-5 text-white">
        <div className="text-xs uppercase tracking-[0.2em] text-slate-400">Wave 1</div>
        <div className="mt-2 text-lg font-semibold">Active identity firewall</div>
        <p className="mt-2 text-sm text-slate-300">Score, explain, and prevent suspicious sessions in real time.</p>
      </div>
    </aside>
  );
}
''')

add('apps/web/src/components/layout/topbar.tsx', r'''
export function Topbar() {
  return (
    <div className="card flex items-center justify-between p-5">
      <div>
        <div className="text-xs font-semibold uppercase tracking-[0.25em] text-slate-400">Digital Identity Protection Layer</div>
        <h2 className="mt-2 text-2xl font-semibold text-slate-900">Wave 1 Dashboard</h2>
      </div>
      <div className="rounded-full border border-emerald-200 bg-emerald-50 px-4 py-2 text-sm font-medium text-emerald-700">
        Prevention mode active
      </div>
    </div>
  );
}
''')

add('apps/web/src/components/dashboard/metric-card.tsx', r'''
import { ReactNode } from 'react';

export function MetricCard({ label, value, hint, accent }: { label: string; value: string | number; hint: string; accent?: ReactNode }) {
  return (
    <div className="card p-5">
      <div className="flex items-start justify-between">
        <div>
          <div className="text-sm text-slate-500">{label}</div>
          <div className="mt-3 text-3xl font-semibold text-slate-900">{value}</div>
          <div className="mt-2 text-sm text-slate-500">{hint}</div>
        </div>
        {accent}
      </div>
    </div>
  );
}
''')

add('apps/web/src/components/risk/risk-ring.tsx', r'''
export function RiskRing({ score, band }: { score: number; band: string }) {
  const angle = Math.min(360, Math.max(0, (score / 100) * 360));
  return (
    <div className="card flex items-center gap-8 p-6">
      <div
        className="flex h-36 w-36 items-center justify-center rounded-full"
        style={{ background: `conic-gradient(#0f172a ${angle}deg, #e2e8f0 ${angle}deg)` }}
      >
        <div className="flex h-24 w-24 flex-col items-center justify-center rounded-full bg-white">
          <div className="text-3xl font-semibold text-slate-900">{score}</div>
          <div className="text-xs uppercase tracking-[0.25em] text-slate-400">risk</div>
        </div>
      </div>
      <div>
        <div className="text-xs font-semibold uppercase tracking-[0.25em] text-slate-400">Current state</div>
        <div className="mt-2 text-2xl font-semibold capitalize text-slate-900">{band}</div>
        <p className="mt-3 max-w-md text-sm text-slate-500">
          InamixAI explains risk before taking action, so prevention feels transparent and controlled rather than disruptive.
        </p>
      </div>
    </div>
  );
}
''')

add('apps/web/src/components/charts/risk-bar-chart.tsx', r'''
'use client';

import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';

export function RiskBarChart({ data }: { data: Array<{ severity: string; count: number }> }) {
  return (
    <div className="card h-[320px] p-5">
      <div className="mb-4 text-lg font-semibold text-slate-900">Threat distribution</div>
      <ResponsiveContainer width="100%" height="85%">
        <BarChart data={data}>
          <XAxis dataKey="severity" />
          <YAxis allowDecimals={false} />
          <Tooltip />
          <Bar dataKey="count" radius={[10, 10, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
''')

add('apps/web/src/components/dashboard/timeline.tsx', r'''
export function Timeline({ items }: { items: Array<{ id: string; label: string; severity: string; score: number; recommended_action: string; created_at: string }> }) {
  return (
    <div className="card p-5">
      <div className="mb-5 text-lg font-semibold text-slate-900">Recent prevention timeline</div>
      <div className="space-y-4">
        {items.map((item) => (
          <div key={item.id} className="flex gap-4 border-l border-slate-200 pl-4">
            <div className="mt-1 h-3 w-3 rounded-full bg-slate-900" />
            <div>
              <div className="flex items-center gap-3">
                <div className="font-medium text-slate-900">{item.label}</div>
                <span className="badge bg-slate-100 text-slate-700 capitalize">{item.severity}</span>
                <span className="badge bg-amber-50 text-amber-700">Score {item.score}</span>
              </div>
              <div className="mt-1 text-sm text-slate-500">Recommended action: {item.recommended_action}</div>
              <div className="mt-1 text-xs text-slate-400">{new Date(item.created_at).toLocaleString()}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
''')

add('apps/web/src/components/dashboard/device-table.tsx', r'''
import { Device } from '@/lib/types';

export function DeviceTable({ devices }: { devices: Device[] }) {
  return (
    <div className="card p-5">
      <div className="mb-5 flex items-center justify-between">
        <div className="text-lg font-semibold text-slate-900">Trusted device center</div>
        <div className="text-sm text-slate-500">{devices.length} devices</div>
      </div>
      <div className="space-y-3">
        {devices.map((device) => (
          <div key={device.id} className="rounded-2xl border border-slate-200 p-4">
            <div className="flex items-center justify-between gap-4">
              <div>
                <div className="font-medium text-slate-900">{device.device_name}</div>
                <div className="mt-1 text-sm text-slate-500">
                  {device.platform} · {device.browser}
                </div>
              </div>
              <div className="text-right">
                <div className="badge bg-slate-100 text-slate-700 capitalize">{device.trust_level}</div>
                <div className="mt-2 text-xs text-slate-400">Last seen {new Date(device.last_seen_at).toLocaleString()}</div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
''')

add('apps/web/src/components/dashboard/session-table.tsx', r'''
import { SessionRecord } from '@/lib/types';

export function SessionTable({ sessions }: { sessions: SessionRecord[] }) {
  return (
    <div className="card p-5">
      <div className="mb-5 flex items-center justify-between">
        <div className="text-lg font-semibold text-slate-900">Session watch</div>
        <div className="text-sm text-slate-500">Real-time identity activity</div>
      </div>
      <div className="space-y-3">
        {sessions.map((session) => (
          <div key={session.id} className="rounded-2xl border border-slate-200 p-4">
            <div className="flex items-center justify-between gap-4">
              <div>
                <div className="font-medium text-slate-900">{session.geo_city || 'Unknown city'}, {session.geo_country || 'Unknown country'}</div>
                <div className="mt-1 text-sm text-slate-500">IP {session.ip_address} · {new Date(session.login_at).toLocaleString()}</div>
                <div className="mt-2 flex flex-wrap gap-2">
                  {Object.entries(session.anomaly_flags).map(([key, value]) => (
                    value ? <span key={key} className="badge bg-rose-50 text-rose-700">{key.replaceAll('_', ' ')}</span> : null
                  ))}
                </div>
              </div>
              <div className="text-right">
                <div className="text-2xl font-semibold text-slate-900">{session.risk_score}</div>
                <div className="mt-1 text-sm capitalize text-slate-500">{session.session_status}</div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
''')

add('apps/web/src/components/dashboard/link-scan-table.tsx', r'''
import { LinkScan } from '@/lib/types';

export function LinkScanTable({ scans }: { scans: LinkScan[] }) {
  return (
    <div className="card p-5">
      <div className="mb-5 text-lg font-semibold text-slate-900">Scam link scanner</div>
      <div className="space-y-4">
        {scans.map((scan) => (
          <div key={scan.id} className="rounded-2xl border border-slate-200 p-4">
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="font-medium break-all text-slate-900">{scan.url}</div>
                <div className="mt-1 text-sm text-slate-500">{scan.domain}</div>
                <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-slate-500">
                  {scan.reasons.items.map((reason) => (
                    <li key={reason}>{reason}</li>
                  ))}
                </ul>
              </div>
              <div className="text-right">
                <div className="text-2xl font-semibold text-slate-900">{scan.risk_score}</div>
                <div className="mt-2 badge bg-rose-50 text-rose-700 capitalize">{scan.verdict}</div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
''')

add('apps/web/src/app/layout.tsx', r'''
import './globals.css';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'InamixAI',
  description: 'Digital Identity Protection Layer',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
''')

add('apps/web/src/app/page.tsx', r'''
import Link from 'next/link';

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-7xl flex-col justify-center px-6 py-16">
      <div className="max-w-3xl">
        <div className="text-xs font-semibold uppercase tracking-[0.3em] text-slate-400">InamixAI</div>
        <h1 className="mt-6 text-5xl font-semibold leading-tight text-slate-950">
          Prevent identity attacks before they happen.
        </h1>
        <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-600">
          InamixAI is a prevention-first identity firewall. It scores suspicious sessions, flags risky links, and triggers real actions before damage spreads.
        </p>
        <div className="mt-10 flex gap-4">
          <Link href="/dashboard" className="rounded-full bg-slate-950 px-6 py-3 text-sm font-medium text-white">
            Open Wave 1 Dashboard
          </Link>
          <a href="http://localhost:8000/docs" className="rounded-full border border-slate-300 px-6 py-3 text-sm font-medium text-slate-700">
            API Docs
          </a>
        </div>
      </div>
    </main>
  );
}
''')

add('apps/web/src/app/dashboard/page.tsx', r'''
import { api } from '@/lib/api';
import { MetricCard } from '@/components/dashboard/metric-card';
import { RiskRing } from '@/components/risk/risk-ring';
import { Sidebar } from '@/components/layout/sidebar';
import { Topbar } from '@/components/layout/topbar';
import { Timeline } from '@/components/dashboard/timeline';
import { SessionTable } from '@/components/dashboard/session-table';
import { DeviceTable } from '@/components/dashboard/device-table';
import { LinkScanTable } from '@/components/dashboard/link-scan-table';
import { RiskBarChart } from '@/components/charts/risk-bar-chart';

export default async function DashboardPage() {
  const [overview, devices, sessions, scans] = await Promise.all([
    api.overview(),
    api.devices(),
    api.sessions(),
    api.scans(),
  ]);

  return (
    <main className="mx-auto max-w-[1600px] p-6">
      <div className="grid gap-6 xl:grid-cols-[260px,1fr]">
        <Sidebar />
        <div className="space-y-6">
          <Topbar />

          <div className="grid gap-6 lg:grid-cols-4">
            <MetricCard label="Suspicious sessions" value={overview.suspicious_sessions} hint="Sessions currently needing review" />
            <MetricCard label="Trusted devices" value={overview.trusted_devices} hint="Known devices with earned trust" />
            <MetricCard label="Recent actions" value={overview.recent_actions} hint="Automatic and manual protections" />
            <MetricCard label="Link scans" value={overview.recent_link_scans} hint="Suspicious URLs analyzed" />
          </div>

          <div className="grid gap-6 xl:grid-cols-[1.1fr,0.9fr]">
            <RiskRing score={overview.active_risk_score} band={overview.active_risk_band} />
            <RiskBarChart data={overview.top_risks} />
          </div>

          <div className="grid gap-6 xl:grid-cols-[1.1fr,0.9fr]">
            <Timeline items={overview.event_timeline} />
            <SessionTable sessions={sessions} />
          </div>

          <div className="grid gap-6 xl:grid-cols-2">
            <DeviceTable devices={devices} />
            <LinkScanTable scans={scans} />
          </div>
        </div>
      </div>
    </main>
  );
}
''')

for path, content in files.items():
    full = base / path
    full.parent.mkdir(parents=True, exist_ok=True)
    full.write_text(content, encoding='utf-8')
print(f'Wrote {len(files)} files')
