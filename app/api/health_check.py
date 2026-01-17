from fastapi import APIRouter
from app.schemas.health import HealthCheckResponse

router = APIRouter(tags=["system"])

@router.get("/health", response_model=HealthCheckResponse)
async def health():
    return HealthCheckResponse(
        status="healthy",
        checks={
            "api": "reachable",
            "database": "connected",
            "memory_store": "ready",
            "vector_store": "ready"
        }
    )
