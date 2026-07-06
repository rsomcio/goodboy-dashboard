from app.database import get_pool


async def list_payments(limit: int = 50, offset: int = 0) -> tuple[list[dict], int]:
    pool = get_pool()
    total = await pool.fetchval("SELECT COUNT(*) FROM payments")
    rows = await pool.fetch(
        """
        SELECT id, status, source_type, created_at, amount_cents,
               order_id, customer_id, card_brand, card_last_4
        FROM payments
        ORDER BY created_at DESC
        LIMIT $1 OFFSET $2
        """,
        limit,
        offset,
    )
    return [dict(row) for row in rows], total
