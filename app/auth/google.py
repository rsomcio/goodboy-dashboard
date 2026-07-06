"""Google OAuth 2.0 Authorization Code Flow helpers."""

import secrets
from urllib.parse import urlencode

import cachecontrol
import httpx
import requests as req_lib
from fastapi import HTTPException, Request, Response
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from app.config import settings

_GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
_GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
_SCOPES = "openid email profile"
_STATE_COOKIE = "oauth_state"
_STATE_MAX_AGE = 600  # 10 minutes

# Reuse a cached requests session so google-auth can cache JWK keys.
_http_session = req_lib.session()
_cached_session = cachecontrol.CacheControl(_http_session)
_google_request = google_requests.Request(session=_cached_session)


def _redirect_uri() -> str:
    return f"{settings.app_base_url}/api/auth/callback"


def build_authorization_url() -> tuple[str, str]:
    """Generate a state token and the Google authorization URL.

    Returns (auth_url, state) - the caller is responsible for setting
    the state cookie on the response so it lands on the correct response object.
    """
    state = secrets.token_urlsafe(32)
    params = {
        "response_type": "code",
        "client_id": settings.google_client_id,
        "redirect_uri": _redirect_uri(),
        "scope": _SCOPES,
        "state": state,
        "access_type": "online",
    }
    return f"{_GOOGLE_AUTH_URL}?{urlencode(params)}", state


def set_state_cookie(response: Response, state: str) -> None:
    """Store the OAuth state value in a short-lived HttpOnly cookie."""
    response.set_cookie(
        key=_STATE_COOKIE,
        value=state,
        max_age=_STATE_MAX_AGE,
        httponly=True,
        secure=settings.app_base_url.startswith("https"),
        samesite="lax",
        path="/",
    )


def verify_oauth_state(request: Request, returned_state: str) -> None:
    """Compare state param against cookie. Raises HTTP 400 on mismatch."""
    expected = request.cookies.get(_STATE_COOKIE)
    if not expected or not secrets.compare_digest(expected, returned_state):
        raise HTTPException(status_code=400, detail="OAuth state mismatch")


def clear_state_cookie(response: Response) -> None:
    response.delete_cookie(key=_STATE_COOKIE, path="/")


async def exchange_code(code: str) -> str:
    """Exchange authorization code for Google ID token. Returns raw id_token string."""
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            _GOOGLE_TOKEN_URL,
            data={
                "code": code,
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "redirect_uri": _redirect_uri(),
                "grant_type": "authorization_code",
            },
        )
    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Token exchange with Google failed")
    payload = resp.json()
    raw_id_token = payload.get("id_token")
    if not raw_id_token:
        raise HTTPException(status_code=502, detail="No id_token in Google response")
    return raw_id_token


def verify_id_token(raw_id_token: str) -> dict:
    """Verify Google ID token signature and claims. Returns claims dict."""
    try:
        claims = id_token.verify_oauth2_token(
            raw_id_token,
            _google_request,
            audience=settings.google_client_id,
        )
    except Exception as exc:
        raise HTTPException(status_code=401, detail=f"Invalid Google token: {exc}") from exc

    if not claims.get("email_verified"):
        raise HTTPException(status_code=401, detail="Google email not verified")

    return claims
