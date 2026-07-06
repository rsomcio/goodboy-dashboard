from fastapi import APIRouter, Depends, Query

from app.auth.session import get_session_user_id
from app.models.customer import CustomerListResponse, CustomerResponse
from app.services.customers_service import list_customers

router = APIRouter(
    prefix="/customers",
    tags=["customers"],
    dependencies=[Depends(get_session_user_id)],
)


@router.get("", response_model=CustomerListResponse)
async def list_customers_endpoint(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> CustomerListResponse:
    rows, total = await list_customers(limit=limit, offset=offset)
    return CustomerListResponse(
        items=[CustomerResponse(**row) for row in rows], total=total, limit=limit, offset=offset
    )
