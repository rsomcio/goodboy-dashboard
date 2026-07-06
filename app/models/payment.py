from datetime import datetime

from pydantic import BaseModel


class PaymentResponse(BaseModel):
    id: str
    status: str | None
    source_type: str | None
    created_at: datetime | None
    amount_cents: int | None
    order_id: str | None
    customer_id: str | None
    card_brand: str | None
    card_last_4: str | None


class PaymentListResponse(BaseModel):
    items: list[PaymentResponse]
    total: int
    limit: int
    offset: int
