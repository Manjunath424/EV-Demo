from fastapi import APIRouter
from datetime import datetime, timezone

router = APIRouter(prefix="/api/health", tags=["Health"])


@router.get("/")
def health_check():
    return {
        "status": "healthy",
        "application": "ChargeWise",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }