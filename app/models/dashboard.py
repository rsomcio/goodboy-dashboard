from datetime import date, datetime

from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_revenue_cents: int
    revenue_change_pct: float | None
    total_orders: int
    orders_change_pct: float | None
    avg_order_value_cents: int
    aov_change_pct: float | None
    total_customers: int
    new_customers_this_week: int
    failed_payments: int
    failed_payments_change_pct: float | None


class RevenueTrendPoint(BaseModel):
    date: date
    revenue_cents: int


class RecentOrder(BaseModel):
    id: str
    ticket_name: str | None
    item_count: int
    total_money_cents: int | None
    created_at: datetime | None


class TopItem(BaseModel):
    name: str
    quantity_sold: float
    revenue_cents: int


class RecentPayment(BaseModel):
    id: str
    status: str | None
    amount_cents: int | None
    card_brand: str | None
    card_last_4: str | None
    source_type: str | None
    created_at: datetime | None
