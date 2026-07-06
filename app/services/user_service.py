"""User lookup and upsert for OAuth login."""

from __future__ import annotations

from typing import Any

from app.database import get_pool


async def get_user_by_id(user_id: str) -> dict[str, Any] | None:
    """Fetch an active user by their UUID. Returns None if not found or deleted."""
    pool = get_pool()
    row = await pool.fetchrow(
        """
        SELECT id::text, google_id, email, username, avatar_url
          FROM users
         WHERE id = $1::uuid
           AND deleted_at IS NULL
        """,
        user_id,
    )
    return dict(row) if row else None


async def get_user_by_google_id(google_id: str) -> dict[str, Any] | None:
    """Fetch an active user by their stable Google subject ID."""
    pool = get_pool()
    row = await pool.fetchrow(
        """
        SELECT id::text, google_id, email, username, avatar_url
          FROM users
         WHERE google_id = $1
           AND deleted_at IS NULL
        """,
        google_id,
    )
    return dict(row) if row else None


async def get_user_by_email(email: str) -> dict[str, Any] | None:
    """Fetch an active user by email (used to link existing rows on first OAuth login)."""
    pool = get_pool()
    row = await pool.fetchrow(
        """
        SELECT id::text, google_id, email, username, avatar_url
          FROM users
         WHERE email = $1
           AND deleted_at IS NULL
        """,
        email,
    )
    return dict(row) if row else None


async def upsert_user_on_login(claims: dict[str, Any]) -> dict[str, Any] | None:
    """
    Called after successful Google token verification.

    Lookup order:
      1. Match by google_id (stable, preferred).
      2. Match by email (links pre-created rows that don't yet have google_id set).
      3. If neither exists, return None (access denied - not in the allowlist).

    On match, update google_id (if missing), avatar_url, and updated_at.
    Returns the user row dict, or None if the email is not in the allowlist.
    """
    google_id: str = claims["sub"]
    email: str = claims["email"]
    avatar_url: str | None = claims.get("picture")
    name: str | None = claims.get("name")

    pool = get_pool()

    # Try stable google_id first.
    user = await get_user_by_google_id(google_id)

    # Fall back to email match (handles pre-seeded rows without google_id).
    if user is None:
        user = await get_user_by_email(email)

    if user is None:
        # Email not in the allowlist - deny access.
        return None

    # Update mutable fields and stamp last login.
    await pool.execute(
        """
        UPDATE users
           SET google_id  = $1,
               avatar_url = COALESCE($2, avatar_url),
               username   = COALESCE(username, $3),
               updated_at = NOW()
         WHERE id = $4::uuid
        """,
        google_id,
        avatar_url,
        name,
        user["id"],
    )

    # Return fresh row.
    return await get_user_by_id(user["id"])
