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
