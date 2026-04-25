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
