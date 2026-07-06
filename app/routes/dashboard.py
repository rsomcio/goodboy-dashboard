from datetime import datetime

from fastapi import APIRouter, Depends, Query

from app.auth.session import get_session_user_id
from app.models.dashboard import (
    DashboardStats,
    RecentOrder,
    RecentPayment,
    RevenueTrendPoint,
    TopItem,
)
from app.services.dashboard_service import (
    get_recent_orders,
    get_recent_payments,
    get_revenue_trend,
    get_stats,
    get_top_items,
)

router = APIRouter(
    prefix="/dashboard",
    tags=["dashboard"],
    dependencies=[Depends(get_session_user_id)],
)


@router.get("/stats", response_model=DashboardStats)
async def stats_endpoint(
    start_date: datetime | None = Query(None),
    end_date: datetime | None = Query(None),
    device: str | None = Query(None),
) -> DashboardStats:
    return DashboardStats(**await get_stats(start_date=start_date, end_date=end_date, device=device))


@router.get("/revenue-trend", response_model=list[RevenueTrendPoint])
async def revenue_trend_endpoint(
    days: int = Query(30, ge=1, le=90),
    start_date: datetime | None = Query(None),
    end_date: datetime | None = Query(None),
    device: str | None = Query(None),
) -> list[RevenueTrendPoint]:
    rows = await get_revenue_trend(days=days, start_date=start_date, end_date=end_date, device=device)
    return [RevenueTrendPoint(**row) for row in rows]


@router.get("/recent-orders", response_model=list[RecentOrder])
async def recent_orders_endpoint(
    limit: int = Query(10, ge=1, le=50),
) -> list[RecentOrder]:
    rows = await get_recent_orders(limit=limit)
    return [RecentOrder(**row) for row in rows]


@router.get("/top-items", response_model=list[TopItem])
async def top_items_endpoint(
    limit: int = Query(5, ge=1, le=20),
    start_date: datetime | None = Query(None),
    end_date: datetime | None = Query(None),
    device: str | None = Query(None),
) -> list[TopItem]:
    rows = await get_top_items(limit=limit, start_date=start_date, end_date=end_date, device=device)
    return [TopItem(**row) for row in rows]


@router.get("/recent-payments", response_model=list[RecentPayment])
async def recent_payments_endpoint(
    limit: int = Query(10, ge=1, le=50),
) -> list[RecentPayment]:
    rows = await get_recent_payments(limit=limit)
    return [RecentPayment(**row) for row in rows]
