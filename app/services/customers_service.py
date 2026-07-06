from app.database import get_pool


async def list_customers(
    limit: int = 50,
    offset: int = 0,
    search: str | None = None,
) -> tuple[list[dict], int]:
    pool = get_pool()

    if search:
        pattern = f"%{search}%"
        where = """
            WHERE given_name ILIKE $1
               OR family_name ILIKE $1
               OR email_address ILIKE $1
        """
        total = await pool.fetchval(
            f"SELECT COUNT(*) FROM customers {where}",  # noqa: S608
            pattern,
        )
        rows = await pool.fetch(
            f"""
            SELECT id, given_name, family_name, email_address, phone_number,
                   company_name, local_created_at, is_active
            FROM customers
            {where}
            ORDER BY local_created_at DESC
            LIMIT $2 OFFSET $3
            """,  # noqa: S608
            pattern,
            limit,
            offset,
        )
    else:
        total = await pool.fetchval("SELECT COUNT(*) FROM customers")
        rows = await pool.fetch(
            """
            SELECT id, given_name, family_name, email_address, phone_number,
                   company_name, local_created_at, is_active
            FROM customers
            ORDER BY local_created_at DESC
            LIMIT $1 OFFSET $2
            """,
            limit,
            offset,
        )

    return [dict(row) for row in rows], total


async def get_customer_detail(customer_id: str) -> dict | None:
    """Fetch a single customer with their last 10 orders and total spend."""
    pool = get_pool()

    customer = await pool.fetchrow(
        """
        SELECT id, given_name, family_name, email_address, phone_number,
               company_name, local_created_at, is_active
        FROM customers
        WHERE id = $1
        """,
        customer_id,
    )
    if customer is None:
        return None

    orders = await pool.fetch(
        """
        SELECT o.id,
               o.created_at,
               o.total_money_cents,
               o.state,
               COUNT(li.id) AS item_count
        FROM orders o
        LEFT JOIN order_line_items li ON li.order_id = o.id
        WHERE o.customer_id = $1
        GROUP BY o.id
        ORDER BY o.created_at DESC
        LIMIT 10
        """,
        customer_id,
    )

    total_spend = await pool.fetchval(
        """
        SELECT COALESCE(SUM(total_money_cents), 0)
        FROM orders
        WHERE customer_id = $1
        """,
        customer_id,
    )

    return {
        **dict(customer),
        "orders": [dict(row) for row in orders],
        "total_spend_cents": total_spend,
    }
