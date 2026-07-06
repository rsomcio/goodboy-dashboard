from fastapi import APIRouter, Depends, HTTPException, Query

from app.auth.session import get_session_user_id
from app.models.customer import CustomerDetail, CustomerListResponse, CustomerResponse
from app.services.customers_service import get_customer_detail, list_customers

router = APIRouter(
    prefix="/customers",
    tags=["customers"],
    dependencies=[Depends(get_session_user_id)],
)


@router.get("", response_model=CustomerListResponse)
async def list_customers_endpoint(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    search: str | None = Query(None, description="Search by name or email"),
) -> CustomerListResponse:
    rows, total = await list_customers(limit=limit, offset=offset, search=search)
    return CustomerListResponse(
        items=[CustomerResponse(**row) for row in rows], total=total, limit=limit, offset=offset
    )


@router.get("/{customer_id}", response_model=CustomerDetail)
async def get_customer_endpoint(customer_id: str) -> CustomerDetail:
    detail = await get_customer_detail(customer_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return CustomerDetail(**detail)
