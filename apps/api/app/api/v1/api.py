from fastapi import APIRouter
from app.api.v1.endpoints.simulation import router as simulation_router
from app.api.v1.endpoints.trusted_devices import router as trusted_devices_router
from app.api.v1.endpoints.alerts import router as alerts_router
from app.api.v1.endpoints.breach_check import router as breach_router
api_router = APIRouter()
api_router.include_router(alerts_router)
api_router.include_router(alerts_router)
api_router.include_router(trusted_devices_router)
api_router.include_router(simulation_router)
api_router.include_router(breach_router)