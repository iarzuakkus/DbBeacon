from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app


def test_database_health_endpoint_when_reachable() -> None:
    with patch(
        "app.api.routes.health.check_database_connection",
        new=AsyncMock(return_value=True),
    ):
        with TestClient(app) as client:
            response = client.get("/api/v1/health/database")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "database": "reachable"}


def test_database_health_endpoint_when_unreachable() -> None:
    with patch(
        "app.api.routes.health.check_database_connection",
        new=AsyncMock(return_value=False),
    ):
        with TestClient(app) as client:
            response = client.get("/api/v1/health/database")

    assert response.status_code == 503
    assert response.json() == {"status": "unhealthy", "database": "unreachable"}
