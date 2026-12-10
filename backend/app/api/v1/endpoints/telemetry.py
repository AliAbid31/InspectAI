from fastapi import APIRouter
from app.schemas.telemetry import TelemetryResponse
from app.services.store_service import store

router = APIRouter()

@router.get("/telemetry", response_model=TelemetryResponse)
async def get_dashboard_telemetry():
    return store.get_telemetry()

@router.get("/rejects")
async def get_rejects_gallery():
    return store.rejects_history