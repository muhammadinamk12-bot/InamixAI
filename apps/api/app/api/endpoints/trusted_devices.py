from datetime import datetime, timezone

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/prevention", tags=["Trusted Device System"])


class TrustedDeviceResponse(BaseModel):
    device_trusted: bool
    action_status: str
    before_risk_score: int
    after_risk_score: int
    risk_status: str
    alert_status: str
    message: str
    updated_at: str


trusted_device_state = {
    "device_trusted": False,
    "risk_score": 82,
    "risk_status": "high",
    "alert_status": "active",
    "updated_at": datetime.now(timezone.utc).isoformat(),
}


@router.get("/trusted-device/status", response_model=TrustedDeviceResponse)
def get_trusted_device_status():
    return TrustedDeviceResponse(
        device_trusted=trusted_device_state["device_trusted"],
        action_status="already_trusted"
        if trusted_device_state["device_trusted"]
        else "not_trusted",
        before_risk_score=82,
        after_risk_score=trusted_device_state["risk_score"],
        risk_status=trusted_device_state["risk_status"],
        alert_status=trusted_device_state["alert_status"],
        message=(
            "This device is trusted. Risk has been reduced."
            if trusted_device_state["device_trusted"]
            else "This device is not trusted yet. Risk remains high."
        ),
        updated_at=trusted_device_state["updated_at"],
    )


@router.post("/trusted-device/trust", response_model=TrustedDeviceResponse)
def trust_current_device():
    before_score = trusted_device_state["risk_score"]

    trusted_device_state["device_trusted"] = True
    trusted_device_state["risk_score"] = 38
    trusted_device_state["risk_status"] = "reduced"
    trusted_device_state["alert_status"] = "mitigated"
    trusted_device_state["updated_at"] = datetime.now(timezone.utc).isoformat()

    return TrustedDeviceResponse(
        device_trusted=True,
        action_status="trusted_device_applied",
        before_risk_score=before_score,
        after_risk_score=38,
        risk_status="reduced",
        alert_status="mitigated",
        message="Trusted device prevention action applied successfully. Identity risk has been reduced.",
        updated_at=trusted_device_state["updated_at"],
    )