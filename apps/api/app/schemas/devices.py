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
