import os

os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost:5432/test")
os.environ.setdefault("LOG_LEVEL", "INFO")
os.environ.setdefault("APP_VERSION", "test")
os.environ.setdefault("GIT_COMMIT", "test")
os.environ.setdefault("GOOGLE_CLIENT_ID", "test-client-id")
os.environ.setdefault("GOOGLE_CLIENT_SECRET", "test-client-secret")
os.environ.setdefault("SESSION_SECRET_KEY", "test-secret-key-for-testing-only")
os.environ.setdefault("APP_BASE_URL", "http://localhost:8000")
os.environ.setdefault("FRONTEND_BASE_URL", "http://localhost:8000")

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

import app.database as database

FAKE_USER_ID = "00000000-0000-0000-0000-000000000001"


def _make_client(*, authenticated: bool = True) -> TestClient:
    """Build a TestClient with database mocked and optional auth override."""
    with (
        patch.object(database, "create_pool", new=AsyncMock()),
        patch.object(database, "close_pool", new=AsyncMock()),
    ):
        from app.auth.session import get_session_user_id
        from app.main import app

        if authenticated:
            app.dependency_overrides[get_session_user_id] = lambda: FAKE_USER_ID

        with TestClient(app, raise_server_exceptions=False) as test_client:
            yield test_client

        app.dependency_overrides.pop(get_session_user_id, None)


@pytest.fixture
def client() -> TestClient:
    """Authenticated client - all protected routes pass."""
    yield from _make_client(authenticated=True)


@pytest.fixture
def unauthed_client() -> TestClient:
    """Unauthenticated client - protected routes return 401."""
    yield from _make_client(authenticated=False)
