from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query

from app.auth.session import get_session_user_id
from app.models.order import (
    OrderDetailListResponse,
    OrderDetailRow,
    OrderListResponse,
    OrderResponse,
    OrderTopItem,
    OrderTotals,
)
from app.services.orders_service import (
    get_order,
    get_order_totals,
    get_top_items_for_range,
    list_order_details,
    list_orders,
)

router = APIRouter(
    prefix="/orders",
    tags=["orders"],
    dependencies=[Depends(get_session_user_id)],
)


def _resolve_range(
    start_date: datetime | None, end_date: datetime | None
) -> tuple[datetime, datetime]:
    resolved_end = end_date or datetime.now(UTC)
    resolved_start = start_date or (resolved_end - timedelta(days=36500))
    return resolved_start, resolved_end


@router.get("", response_model=OrderListResponse)
async def list_orders_endpoint(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> OrderListResponse:
    rows, total = await list_orders(limit=limit, offset=offset)
    return OrderListResponse(
        items=[OrderResponse(**row) for row in rows], total=total, limit=limit, offset=offset
    )


@router.get("/details", response_model=OrderDetailListResponse)
async def list_order_details_endpoint(
    start_date: datetime | None = Query(None, description="Inclusive range start (UTC)"),
    end_date: datetime | None = Query(None, description="Exclusive range end (UTC)"),
    device: str | None = Query(
        None, description="Filter by device_name, or 'unknown' for null/blank"
    ),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> OrderDetailListResponse:
    resolved_start, resolved_end = _resolve_range(start_date, end_date)

    rows, total = await list_order_details(
        start_date=resolved_start,
        end_date=resolved_end,
        device=device,
        limit=limit,
        offset=offset,
    )
    return OrderDetailListResponse(
        items=[OrderDetailRow(**row) for row in rows], total=total, limit=limit, offset=offset
    )


@router.get("/totals", response_model=OrderTotals)
async def order_totals_endpoint(
    start_date: datetime | None = Query(None, description="Inclusive range start (UTC)"),
    end_date: datetime | None = Query(None, description="Exclusive range end (UTC)"),
    device: str | None = Query(
        None, description="Filter by device_name, or 'unknown' for null/blank"
    ),
) -> OrderTotals:
    resolved_start, resolved_end = _resolve_range(start_date, end_date)

    totals = await get_order_totals(start_date=resolved_start, end_date=resolved_end, device=device)
    return OrderTotals(**totals)


@router.get("/top-items", response_model=list[OrderTopItem])
async def order_top_items_endpoint(
    start_date: datetime | None = Query(None, description="Inclusive range start (UTC)"),
    end_date: datetime | None = Query(None, description="Exclusive range end (UTC)"),
    device: str | None = Query(
        None, description="Filter by device_name, or 'unknown' for null/blank"
    ),
    limit: int = Query(5, ge=1, le=20),
) -> list[OrderTopItem]:
    resolved_start, resolved_end = _resolve_range(start_date, end_date)

    rows = await get_top_items_for_range(
        start_date=resolved_start, end_date=resolved_end, device=device, limit=limit
    )
    return [OrderTopItem(**row) for row in rows]


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order_endpoint(order_id: str) -> OrderResponse:
    row = await get_order(order_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return OrderResponse(**row)
