from datetime import datetime

from pydantic import BaseModel


class OrderResponse(BaseModel):
    id: str
    location_id: str | None
    customer_id: str | None
    state: str | None
    ticket_name: str | None
    created_at: datetime | None
    closed_at: datetime | None
    total_money_cents: int | None
    item_count: int


class OrderListResponse(BaseModel):
    items: list[OrderResponse]
    total: int
    limit: int
    offset: int


class OrderDetailRow(BaseModel):
    date: datetime | None
    item_name: str | None
    quantity: float | None
    price_cents: int | None
    card_brand: str | None
    card_last_4: str | None
    card_exp_month: int | None
    card_exp_year: int | None
    device_name: str | None
    given_name: str | None
    family_name: str | None
    email_address: str | None
    phone_number: str | None


class OrderDetailListResponse(BaseModel):
    items: list[OrderDetailRow]
    total: int
    limit: int
    offset: int


class OrderTotals(BaseModel):
    total_orders: int
    total_sum_cents: int
    avg_order_value_cents: int
    total_customers: int


class OrderTopItem(BaseModel):
    name: str
    quantity_sold: float
    revenue_cents: int
