from datetime import UTC, datetime, timedelta

from app.database import get_pool


def _pct_change(current: float, previous: float) -> float | None:
    if previous == 0:
        return None
    return round((current - previous) / previous * 100, 1)


async def get_stats() -> dict:
    pool = get_pool()
    now = datetime.now(UTC)
    week_start = now - timedelta(days=7)
    prev_week_start = now - timedelta(days=14)

    revenue_row = await pool.fetchrow(
        "SELECT COALESCE(SUM(amount_cents), 0) AS total, COUNT(*) AS cnt "
        "FROM payments WHERE status = 'COMPLETED'"
    )
    revenue_this_week = await pool.fetchrow(
        "SELECT COALESCE(SUM(amount_cents), 0) AS total, COUNT(*) AS cnt "
        "FROM payments WHERE status = 'COMPLETED' AND created_at >= $1",
        week_start,
    )
    revenue_prev_week = await pool.fetchrow(
        "SELECT COALESCE(SUM(amount_cents), 0) AS total, COUNT(*) AS cnt "
        "FROM payments WHERE status = 'COMPLETED' AND created_at >= $1 AND created_at < $2",
        prev_week_start,
        week_start,
    )

    orders_total = await pool.fetchval("SELECT COUNT(*) FROM orders")
    orders_this_week = await pool.fetchval(
        "SELECT COUNT(*) FROM orders WHERE created_at >= $1", week_start
    )
    orders_prev_week = await pool.fetchval(
        "SELECT COUNT(*) FROM orders WHERE created_at >= $1 AND created_at < $2",
        prev_week_start,
        week_start,
    )

    customers_total = await pool.fetchval("SELECT COUNT(*) FROM customers")
    new_customers_this_week = await pool.fetchval(
        "SELECT COUNT(*) FROM customers WHERE local_created_at >= $1", week_start
    )

    failed_total = await pool.fetchval("SELECT COUNT(*) FROM payments WHERE status = 'FAILED'")
    failed_this_week = await pool.fetchval(
        "SELECT COUNT(*) FROM payments WHERE status = 'FAILED' AND created_at >= $1",
        week_start,
    )
    failed_prev_week = await pool.fetchval(
        "SELECT COUNT(*) FROM payments WHERE status = 'FAILED' "
        "AND created_at >= $1 AND created_at < $2",
        prev_week_start,
        week_start,
    )

    total_revenue_cents = revenue_row["total"]
    total_completed_payments = revenue_row["cnt"]
    avg_order_value_cents = (
        int(total_revenue_cents / total_completed_payments) if total_completed_payments else 0
    )

    aov_this_week = (
        int(revenue_this_week["total"] / revenue_this_week["cnt"])
        if revenue_this_week["cnt"]
        else 0
    )
    aov_prev_week = (
        int(revenue_prev_week["total"] / revenue_prev_week["cnt"])
        if revenue_prev_week["cnt"]
        else 0
    )

    return {
        "total_revenue_cents": total_revenue_cents,
        "revenue_change_pct": _pct_change(revenue_this_week["total"], revenue_prev_week["total"]),
        "total_orders": orders_total,
        "orders_change_pct": _pct_change(orders_this_week, orders_prev_week),
        "avg_order_value_cents": avg_order_value_cents,
        "aov_change_pct": _pct_change(aov_this_week, aov_prev_week),
        "total_customers": customers_total,
        "new_customers_this_week": new_customers_this_week,
        "failed_payments": failed_total,
        "failed_payments_change_pct": _pct_change(failed_this_week, failed_prev_week),
    }


async def get_revenue_trend(days: int = 30) -> list[dict]:
    pool = get_pool()
    rows = await pool.fetch(
        """
        SELECT d.day::date AS day, COALESCE(SUM(p.amount_cents), 0) AS revenue_cents
        FROM generate_series(
            CURRENT_DATE - ($1::int - 1), CURRENT_DATE, interval '1 day'
        ) AS d(day)
        LEFT JOIN payments p
            ON p.status = 'COMPLETED'
            AND date_trunc('day', p.created_at) = d.day
        GROUP BY d.day
        ORDER BY d.day
        """,
        days,
    )
    return [{"date": row["day"], "revenue_cents": row["revenue_cents"]} for row in rows]


async def get_recent_orders(limit: int = 10) -> list[dict]:
    pool = get_pool()
    rows = await pool.fetch(
        """
        SELECT o.id, o.ticket_name, o.total_money_cents, o.created_at,
               COALESCE(li.item_count, 0) AS item_count
        FROM orders o
        LEFT JOIN (
            SELECT order_id, COUNT(*) AS item_count
            FROM order_line_items
            GROUP BY order_id
        ) li ON li.order_id = o.id
        ORDER BY o.created_at DESC
        LIMIT $1
        """,
        limit,
    )
    return [dict(row) for row in rows]


async def get_top_items(limit: int = 5) -> list[dict]:
    pool = get_pool()
    rows = await pool.fetch(
        """
        SELECT name,
               SUM(quantity) AS quantity_sold,
               SUM(total_money_cents) AS revenue_cents
        FROM order_line_items
        WHERE name IS NOT NULL AND name != ''
        GROUP BY name
        ORDER BY revenue_cents DESC
        LIMIT $1
        """,
        limit,
    )
    return [dict(row) for row in rows]


async def get_recent_payments(limit: int = 10) -> list[dict]:
    pool = get_pool()
    rows = await pool.fetch(
        """
        SELECT id, status, amount_cents, card_brand, card_last_4, source_type, created_at
        FROM payments
        ORDER BY created_at DESC
        LIMIT $1
        """,
        limit,
    )
    return [dict(row) for row in rows]
