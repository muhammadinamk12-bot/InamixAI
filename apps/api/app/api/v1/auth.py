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
@router.post("/onboarding")
def onboarding(data: dict, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    current_user.full_name = data.get("name")
    current_user.phone = data.get("phone")
    db.commit()

    return {"status": "saved"}