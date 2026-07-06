from datetime import datetime

from pydantic import BaseModel


class CustomerResponse(BaseModel):
    id: str
    given_name: str | None
    family_name: str | None
    email_address: str | None
    phone_number: str | None
    company_name: str | None
    local_created_at: datetime | None
    is_active: bool | None


class CustomerListResponse(BaseModel):
    items: list[CustomerResponse]
    total: int
    limit: int
    offset: int
