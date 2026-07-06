from datetime import datetime

from app.database import get_pool


async def list_orders(limit: int = 50, offset: int = 0) -> tuple[list[dict], int]:
    pool = get_pool()
    total = await pool.fetchval("SELECT COUNT(*) FROM orders")
    rows = await pool.fetch(
        """
        SELECT o.id, o.location_id, o.customer_id, o.state, o.ticket_name,
               o.created_at, o.closed_at, o.total_money_cents,
               COALESCE(li.item_count, 0) AS item_count
        FROM orders o
        LEFT JOIN (
            SELECT order_id, COUNT(*) AS item_count
            FROM order_line_items
            GROUP BY order_id
        ) li ON li.order_id = o.id
        ORDER BY o.created_at DESC
        LIMIT $1 OFFSET $2
        """,
        limit,
        offset,
    )
    return [dict(row) for row in rows], total


async def get_order(order_id: str) -> dict | None:
    pool = get_pool()
    row = await pool.fetchrow(
        """
        SELECT o.id, o.location_id, o.customer_id, o.state, o.ticket_name,
               o.created_at, o.closed_at, o.total_money_cents,
               COALESCE(li.item_count, 0) AS item_count
        FROM orders o
        LEFT JOIN (
            SELECT order_id, COUNT(*) AS item_count
            FROM order_line_items
            GROUP BY order_id
        ) li ON li.order_id = o.id
        WHERE o.id = $1
        """,
        order_id,
    )
    return dict(row) if row else None


_ORDER_PAYMENT_CTE = """
    WITH order_payment AS (
        SELECT DISTINCT ON (order_id)
            order_id, customer_id, card_brand, card_last_4, card_exp_month,
            card_exp_year, device_name, amount_cents
        FROM payments
        ORDER BY order_id, (status = 'COMPLETED') DESC, created_at DESC
    )
"""

_ORDER_DETAILS_BASE_QUERY = """
    FROM orders o
    JOIN order_line_items li
        ON li.order_id = o.id
    LEFT JOIN order_payment p
        ON p.order_id = o.id
    LEFT JOIN customers c
        ON c.id = COALESCE(o.customer_id, p.customer_id)
    WHERE o.created_at >= $1 AND o.created_at < $2
"""

_ORDER_TOTALS_BASE_QUERY = """
    FROM orders o
    LEFT JOIN order_payment p
        ON p.order_id = o.id
    LEFT JOIN customers c
        ON c.id = COALESCE(o.customer_id, p.customer_id)
    WHERE o.created_at >= $1 AND o.created_at < $2
"""


def _device_filter_clause(device: str | None, param_index: int) -> tuple[str, list]:
    """Returns (sql_fragment, extra_params) for an optional device_name filter."""
    if device is None:
        return "", []
    if device == "unknown":
        return " AND (p.device_name IS NULL OR p.device_name = '')", []
    return f" AND p.device_name = ${param_index}", [device]


async def list_order_details(
    start_date: datetime,
    end_date: datetime,
    device: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[dict], int]:
    pool = get_pool()

    device_clause, device_params = _device_filter_clause(device, 3)

    total = await pool.fetchval(
        f"{_ORDER_PAYMENT_CTE} SELECT COUNT(*) {_ORDER_DETAILS_BASE_QUERY}{device_clause}",
        start_date,
        end_date,
        *device_params,
    )

    limit_param = 3 + len(device_params)
    offset_param = 4 + len(device_params)

    rows = await pool.fetch(
        f"""
        {_ORDER_PAYMENT_CTE}
        SELECT
            o.created_at                            AS date,
            li.name                                 AS item_name,
            li.quantity,
            li.base_price_money_cents               AS price_cents,
            p.card_brand,
            p.card_last_4,
            p.card_exp_month,
            p.card_exp_year,
            p.device_name,
            c.given_name,
            c.family_name,
            c.email_address,
            c.phone_number
        {_ORDER_DETAILS_BASE_QUERY}{device_clause}
        ORDER BY o.created_at DESC, o.id, li.name
        LIMIT ${limit_param} OFFSET ${offset_param}
        """,
        start_date,
        end_date,
        *device_params,
        limit,
        offset,
    )
    return [dict(row) for row in rows], total


async def get_order_totals(
    start_date: datetime,
    end_date: datetime,
    device: str | None = None,
) -> dict:
    pool = get_pool()

    device_clause, device_params = _device_filter_clause(device, 3)

    row = await pool.fetchrow(
        f"""
        {_ORDER_PAYMENT_CTE}
        SELECT
            COUNT(*) AS total_orders,
            COALESCE(SUM(o.total_money_cents), 0) AS total_sum_cents,
            COALESCE(AVG(o.total_money_cents), 0) AS avg_order_value_cents,
            COUNT(DISTINCT COALESCE(o.customer_id, p.customer_id)) AS total_customers
        {_ORDER_TOTALS_BASE_QUERY}{device_clause}
        """,
        start_date,
        end_date,
        *device_params,
    )
    return {
        "total_orders": row["total_orders"],
        "total_sum_cents": row["total_sum_cents"],
        "avg_order_value_cents": int(row["avg_order_value_cents"]),
        "total_customers": row["total_customers"],
    }


async def get_top_items_for_range(
    start_date: datetime,
    end_date: datetime,
    device: str | None = None,
    limit: int = 5,
) -> list[dict]:
    pool = get_pool()

    device_clause, device_params = _device_filter_clause(device, 3)
    limit_param = 3 + len(device_params)

    rows = await pool.fetch(
        f"""
        {_ORDER_PAYMENT_CTE}
        SELECT
            li.name,
            SUM(li.quantity) AS quantity_sold,
            SUM(li.total_money_cents) AS revenue_cents
        FROM orders o
        JOIN order_line_items li
            ON li.order_id = o.id
        LEFT JOIN order_payment p
            ON p.order_id = o.id
        WHERE o.created_at >= $1 AND o.created_at < $2
            AND li.name IS NOT NULL AND li.name != ''
            {device_clause}
        GROUP BY li.name
        ORDER BY revenue_cents DESC
        LIMIT ${limit_param}
        """,
        start_date,
        end_date,
        *device_params,
        limit,
    )
    return [dict(row) for row in rows]
