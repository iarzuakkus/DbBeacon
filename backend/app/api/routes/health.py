from fastapi import APIRouter, Response, status

from app.core.config import settings
from app.core.database import check_database_connection
from app.schemas.health import DatabaseHealthResponse, HealthResponse


router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["health"])
async def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        service="dbbeacon-api",
        environment=settings.APP_ENV,
    )


@router.get(
    "/health/database",
    response_model=DatabaseHealthResponse,
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"model": DatabaseHealthResponse}},
    tags=["health"],
)
async def database_health_check(response: Response) -> DatabaseHealthResponse:
    if await check_database_connection():
        return DatabaseHealthResponse(status="healthy", database="reachable")

    response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return DatabaseHealthResponse(status="unhealthy", database="unreachable")
