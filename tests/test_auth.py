"""Tests for Google OAuth login flow and session management."""

from unittest.mock import AsyncMock, patch

from tests.conftest import FAKE_USER_ID

# ---------------------------------------------------------------------------
# /api/auth/login
# ---------------------------------------------------------------------------


def test_login_redirects_to_google(client) -> None:
    resp = client.get("/api/auth/login", follow_redirects=False)
    assert resp.status_code == 302
    location = resp.headers["location"]
    assert "accounts.google.com" in location
    assert "response_type=code" in location
    assert "test-client-id" in location
    assert "openid" in location


def test_login_sets_state_cookie(client) -> None:
    resp = client.get("/api/auth/login", follow_redirects=False)
    assert "oauth_state" in resp.cookies


# ---------------------------------------------------------------------------
# /api/auth/callback
# ---------------------------------------------------------------------------


def test_callback_state_mismatch_returns_400(client) -> None:
    # No state cookie set - any state value should be rejected.
    resp = client.get(
        "/api/auth/callback",
        params={"code": "fake-code", "state": "tampered-state"},
        follow_redirects=False,
    )
    assert resp.status_code == 400


def test_callback_user_cancelled_redirects_to_login(client) -> None:
    resp = client.get(
        "/api/auth/callback",
        params={"code": "", "state": "", "error": "access_denied"},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert "/login" in resp.headers["location"]
    assert "cancelled" in resp.headers["location"]


def test_callback_valid_user_sets_session_cookie(client) -> None:
    fake_claims = {
        "sub": "google-sub-123",
        "email": "staff@goodboypizza.com",
        "email_verified": True,
        "name": "Staff Member",
        "picture": "https://example.com/photo.jpg",
    }
    fake_user = {
        "id": FAKE_USER_ID,
        "email": "staff@goodboypizza.com",
        "username": "Staff Member",
        "avatar_url": "https://example.com/photo.jpg",
    }

    # Set up the state cookie first.
    login_resp = client.get("/api/auth/login", follow_redirects=False)
    state_cookie = login_resp.cookies["oauth_state"]

    with (
        patch("app.routes.auth.exchange_code", new=AsyncMock(return_value="raw-id-token")),
        patch("app.routes.auth.verify_id_token", return_value=fake_claims),
        patch("app.routes.auth.upsert_user_on_login", new=AsyncMock(return_value=fake_user)),
    ):
        resp = client.get(
            "/api/auth/callback",
            params={"code": "auth-code", "state": state_cookie},
            follow_redirects=False,
        )

    assert resp.status_code == 302
    assert "session" in resp.cookies


def test_callback_unknown_user_redirects_to_denied(client) -> None:
    fake_claims = {
        "sub": "google-sub-unknown",
        "email": "unknown@gmail.com",
        "email_verified": True,
        "name": "Unknown",
        "picture": None,
    }

    login_resp = client.get("/api/auth/login", follow_redirects=False)
    state_cookie = login_resp.cookies["oauth_state"]

    with (
        patch("app.routes.auth.exchange_code", new=AsyncMock(return_value="raw-id-token")),
        patch("app.routes.auth.verify_id_token", return_value=fake_claims),
        patch("app.routes.auth.upsert_user_on_login", new=AsyncMock(return_value=None)),
    ):
        resp = client.get(
            "/api/auth/callback",
            params={"code": "auth-code", "state": state_cookie},
            follow_redirects=False,
        )

    assert resp.status_code == 302
    location = resp.headers["location"]
    assert "/denied" in location
    assert "unknown%40gmail.com" in location or "unknown@gmail.com" in location


# ---------------------------------------------------------------------------
# /api/auth/me
# ---------------------------------------------------------------------------


def test_me_authenticated(client, monkeypatch) -> None:
    fake_user = {
        "id": FAKE_USER_ID,
        "email": "staff@goodboypizza.com",
        "username": "Staff",
        "avatar_url": None,
    }
    import app.routes.auth as auth_routes

    monkeypatch.setattr(auth_routes, "get_user_by_id", AsyncMock(return_value=fake_user))

    resp = client.get("/api/auth/me")
    assert resp.status_code == 200
    body = resp.json()
    assert body["email"] == "staff@goodboypizza.com"
    assert body["id"] == FAKE_USER_ID


def test_me_unauthenticated(unauthed_client) -> None:
    resp = unauthed_client.get("/api/auth/me")
    assert resp.status_code == 401


# ---------------------------------------------------------------------------
# /api/auth/logout
# ---------------------------------------------------------------------------


def test_logout_clears_session(client) -> None:
    resp = client.post("/api/auth/logout")
    assert resp.status_code == 200
    assert resp.json() == {"ok": True}
    # Cookie should be cleared (max-age=0 or deleted).
    cookie = resp.cookies.get("session")
    assert cookie is None or cookie == ""


# ---------------------------------------------------------------------------
# Protected route enforcement
# ---------------------------------------------------------------------------


def test_protected_route_requires_auth(unauthed_client) -> None:
    resp = unauthed_client.get("/api/dashboard/stats")
    assert resp.status_code == 401


def test_protected_orders_route_requires_auth(unauthed_client) -> None:
    resp = unauthed_client.get("/api/orders/totals")
    assert resp.status_code == 401


def test_health_is_public(unauthed_client) -> None:
    """Health check must remain public - no auth required."""
    resp = unauthed_client.get("/api/health")
    assert resp.status_code == 200
