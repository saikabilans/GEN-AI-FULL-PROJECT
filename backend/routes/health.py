from fastapi import APIRouter
from backend.config import APP_NAME
from backend.services.database_service import get_database_status

router = APIRouter(tags=["Health"])

@router.get("/health")
def health_check():
    return {"status": "ok", "application": APP_NAME}

@router.get("/health/database")
def database_health():
    return get_database_status()