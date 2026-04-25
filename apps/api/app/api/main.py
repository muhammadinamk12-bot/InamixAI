from app.api.v1.endpoints.ai_decisions import router as ai_decisions_router
from fastapi import APIRouter

from app.api.v1.api import api_router as api_v1_router

api_router = APIRouter()
api_router.include_router(ai_decisions_router)
api_router.include_router(api_v1_router)