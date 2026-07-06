from fastapi import APIRouter

from app.config import settings

router = APIRouter(tags=["meta"])


@router.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@router.get("/version")
async def version() -> dict:
    return {"version": settings.app_version, "commit": settings.git_commit}
