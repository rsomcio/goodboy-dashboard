from fastapi import APIRouter, Depends, Query

from app.auth.session import get_session_user_id
from app.models.payment import PaymentListResponse, PaymentResponse
from app.services.payments_service import list_payments

router = APIRouter(
    prefix="/payments",
    tags=["payments"],
    dependencies=[Depends(get_session_user_id)],
)


@router.get("", response_model=PaymentListResponse)
async def list_payments_endpoint(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> PaymentListResponse:
    rows, total = await list_payments(limit=limit, offset=offset)
    return PaymentListResponse(
        items=[PaymentResponse(**row) for row in rows], total=total, limit=limit, offset=offset
    )
