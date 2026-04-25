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
