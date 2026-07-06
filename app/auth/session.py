"""Signed HttpOnly session cookie using itsdangerous."""

from fastapi import HTTPException, Request, Response
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.config import settings

_SESSION_COOKIE = "session"
_SESSION_MAX_AGE = 60 * 60 * 24 * 7  # 7 days in seconds

_serializer = URLSafeTimedSerializer(settings.session_secret_key, salt="session-v1")


def create_session_cookie(response: Response, user_id: str) -> None:
    """Sign user_id and set it as a secure HttpOnly session cookie."""
    token = _serializer.dumps({"uid": user_id})
    response.set_cookie(
        key=_SESSION_COOKIE,
        value=token,
        max_age=_SESSION_MAX_AGE,
        httponly=True,
        secure=settings.app_base_url.startswith("https"),
        samesite="lax",
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    """Expire the session cookie immediately."""
    response.delete_cookie(key=_SESSION_COOKIE, path="/")


def get_session_user_id(request: Request) -> str:
    """Read and verify the session cookie. Raises HTTP 401 on failure."""
    token = request.cookies.get(_SESSION_COOKIE)
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        data = _serializer.loads(token, max_age=_SESSION_MAX_AGE)
        return str(data["uid"])
    except SignatureExpired as exc:
        raise HTTPException(status_code=401, detail="Session expired") from exc
    except (BadSignature, KeyError) as exc:
        raise HTTPException(status_code=401, detail="Invalid session") from exc
