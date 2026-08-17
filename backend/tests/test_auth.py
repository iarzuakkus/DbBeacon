from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.security import create_access_token
from app.main import app
from app.models import User


def build_user(
    *,
    email: str = "user@example.com",
    is_active: bool = True,
) -> User:
    now = datetime.now(timezone.utc)
    return User(
        id=uuid4(),
        email=email,
        hashed_password="argon2-hash-not-returned-by-the-api",
        full_name="Example User",
        is_active=is_active,
        is_superuser=False,
        created_at=now,
        updated_at=now,
    )


def test_register_user_and_normalize_email() -> None:
    user = build_user()
    create_user_mock = AsyncMock(return_value=user)

    with (
        patch(
            "app.services.auth.get_user_by_email",
            new=AsyncMock(return_value=None),
        ),
        patch("app.services.auth.create_user", new=create_user_mock),
        patch("app.services.auth.hash_password", return_value="argon2-hash"),
        TestClient(app) as client,
    ):
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "  User@Example.COM  ",
                "password": "secure-password",
                "full_name": "  Example User  ",
            },
        )

    assert response.status_code == 201
    assert response.json()["email"] == "user@example.com"
    assert "hashed_password" not in response.json()
    assert create_user_mock.await_args.kwargs["email"] == "user@example.com"
    assert create_user_mock.await_args.kwargs["full_name"] == "Example User"


def test_register_duplicate_email() -> None:
    with (
        patch(
            "app.services.auth.get_user_by_email",
            new=AsyncMock(return_value=build_user()),
        ),
        TestClient(app) as client,
    ):
        response = client.post(
            "/api/v1/auth/register",
            json={"email": "user@example.com", "password": "secure-password"},
        )

    assert response.status_code == 409
    assert response.json()["detail"] == "An account with this email already exists."


def test_login_success() -> None:
    with (
        patch(
            "app.services.auth.get_user_by_email",
            new=AsyncMock(return_value=build_user()),
        ),
        patch("app.services.auth.verify_password", return_value=True),
        patch("app.services.auth.create_access_token", return_value="access-token"),
        TestClient(app) as client,
    ):
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "USER@example.com", "password": "secure-password"},
        )

    assert response.status_code == 200
    assert response.json() == {
        "access_token": "access-token",
        "token_type": "bearer",
        "expires_in": 1800,
    }


def test_login_wrong_password() -> None:
    with (
        patch(
            "app.services.auth.get_user_by_email",
            new=AsyncMock(return_value=build_user()),
        ),
        patch("app.services.auth.verify_password", return_value=False),
        TestClient(app) as client,
    ):
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "user@example.com", "password": "wrong-password"},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."


def test_login_unknown_email() -> None:
    with (
        patch(
            "app.services.auth.get_user_by_email",
            new=AsyncMock(return_value=None),
        ),
        TestClient(app) as client,
    ):
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "missing@example.com", "password": "wrong-password"},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."


def test_inactive_user_cannot_login() -> None:
    with (
        patch(
            "app.services.auth.get_user_by_email",
            new=AsyncMock(return_value=build_user(is_active=False)),
        ),
        patch("app.services.auth.verify_password", return_value=True),
        TestClient(app) as client,
    ):
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "user@example.com", "password": "secure-password"},
        )

    assert response.status_code == 403


def test_me_with_valid_token() -> None:
    user = build_user()
    token = create_access_token(user.id)

    with (
        patch(
            "app.api.dependencies.auth.get_user_by_id",
            new=AsyncMock(return_value=user),
        ),
        TestClient(app) as client,
    ):
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 200
    assert response.json()["id"] == str(user.id)
    assert "hashed_password" not in response.json()


def test_me_without_token() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_with_invalid_token() -> None:
    with TestClient(app) as client:
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid-token"},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials."
