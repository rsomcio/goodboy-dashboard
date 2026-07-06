from app.database import get_pool


async def list_customers(limit: int = 50, offset: int = 0) -> tuple[list[dict], int]:
    pool = get_pool()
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
