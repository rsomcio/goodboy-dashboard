"""Google OAuth 2.0 login/logout endpoints."""

from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Query, Request, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from app.auth.google import (
    build_authorization_url,
    clear_state_cookie,
    exchange_code,
    verify_id_token,
    verify_oauth_state,
)
from app.auth.session import clear_session_cookie, create_session_cookie, get_session_user_id
from app.config import settings
from app.services.user_service import get_user_by_id, upsert_user_on_login

router = APIRouter(prefix="/auth", tags=["auth"])


class UserMe(BaseModel):
    id: str
    email: str
    username: str | None
    avatar_url: str | None


@router.get("/login")
async def login(response: Response) -> RedirectResponse:
    """Kick off Google OAuth flow. Redirects browser to Google's consent screen."""
    auth_url = build_authorization_url(response)
    redirect = RedirectResponse(url=auth_url, status_code=302)
    # Copy the state cookie set on `response` onto the redirect response.
    for header_name, header_value in response.headers.items():
        if header_name.lower() == "set-cookie":
            redirect.headers.append(header_name, header_value)
    return redirect


@router.get("/callback")
async def callback(
    request: Request,
    code: str = Query(...),
    state: str = Query(...),
    error: str | None = Query(None),
) -> RedirectResponse:
    """Google redirects here after user consent. Verify, look up user, set session."""
    frontend_base = settings.frontend_origin

    # Handle user-cancelled / error from Google.
    if error:
        return RedirectResponse(url=f"{frontend_base}/login?error=cancelled", status_code=302)

    # Verify CSRF state.
    verify_oauth_state(request, state)

    # Exchange code for id_token.
    raw_id_token = await exchange_code(code)

    # Verify id_token and extract claims.
    claims = verify_id_token(raw_id_token)

    # Look up user in allowlist.
    user = await upsert_user_on_login(claims)

    response = RedirectResponse(url=frontend_base, status_code=302)
    clear_state_cookie(response)

    if user is None:
        # Not in the users table - show access denied page.
        denied_url = f"{frontend_base}/denied?{urlencode({'email': claims['email']})}"
        response = RedirectResponse(url=denied_url, status_code=302)
        clear_state_cookie(response)
        return response

    create_session_cookie(response, user["id"])
    return response


@router.get("/me", response_model=UserMe)
async def me(user_id: str = Depends(get_session_user_id)) -> UserMe:
    """Return the currently authenticated user. Used by the frontend auth guard."""
    user = await get_user_by_id(user_id)
    if user is None:
        from fastapi import HTTPException

        raise HTTPException(status_code=401, detail="User not found")
    return UserMe(**user)


@router.post("/logout")
async def logout(response: Response) -> dict:
    """Clear the session cookie."""
    clear_session_cookie(response)
    return {"ok": True}
