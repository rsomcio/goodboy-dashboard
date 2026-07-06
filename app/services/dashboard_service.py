from datetime import UTC, datetime, timedelta

from app.database import get_pool


def _pct_change(current: float, previous: float) -> float | None:
    if previous == 0:
        return None
    return round((current - previous) / previous * 100, 1)


def _device_join_and_clause(device: str | None, param_index: int) -> tuple[str, str, list]:
    """
    Returns (join_sql, where_sql, extra_params) for an optional device filter.

    The caller joins payments via orders.id -> payments.order_id, then appends
    the where fragment.  When device is None no join or filter is added.
    """
    if device is None:
        return "", "", []
    join = (
        " LEFT JOIN payments _dp ON _dp.order_id = o.id"
        " AND _dp.status = 'COMPLETED'"
    )
    if device == "unknown":
        where = " AND (_dp.device_name IS NULL OR _dp.device_name = '')"
        return join, where, []
    where = f" AND _dp.device_name = ${param_index}"
    return join, where, [device]


async def get_stats(
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    device: str | None = None,
) -> dict:
    pool = get_pool()
    now = datetime.now(UTC)

    # Resolve the filter window (also used as the "current period" for trend)
    resolved_end = end_date or now
    resolved_start = start_date or (now - timedelta(days=365 * 10))

    # Half-window for week-over-week comparison inside the selected range
    window_seconds = (resolved_end - resolved_start).total_seconds()
    half_delta = timedelta(seconds=window_seconds / 2)
    midpoint = resolved_start + half_delta

    # Device join/clause for payments-based queries
    device_join, device_clause, device_params = _device_join_and_clause(device, 3)

    # ── Revenue (from payments, scoped to date range + device) ──────────────
    # Total within range
    if device is None:
        revenue_row = await pool.fetchrow(
            "SELECT COALESCE(SUM(amount_cents), 0) AS total, COUNT(*) AS cnt "
            "FROM payments "
            "WHERE status = 'COMPLETED' AND created_at >= $1 AND created_at < $2",
            resolved_start,
            resolved_end,
        )
        revenue_first_half = await pool.fetchrow(
            "SELECT COALESCE(SUM(amount_cents), 0) AS total, COUNT(*) AS cnt "
            "FROM payments "
            "WHERE status = 'COMPLETED' AND created_at >= $1 AND created_at < $2",
            resolved_start,
            midpoint,
        )
        revenue_second_half = await pool.fetchrow(
            "SELECT COALESCE(SUM(amount_cents), 0) AS total, COUNT(*) AS cnt "
            "FROM payments "
            "WHERE status = 'COMPLETED' AND created_at >= $1 AND created_at < $2",
            midpoint,
            resolved_end,
        )
    else:
        # Device filter: payments directly have device_name
        def _dev_clause(p_idx: int) -> str:
            if device == "unknown":
                return " AND (device_name IS NULL OR device_name = '')"
            return f" AND device_name = ${p_idx}"

        dc = _dev_clause(3)
        revenue_row = await pool.fetchrow(
            f"SELECT COALESCE(SUM(amount_cents), 0) AS total, COUNT(*) AS cnt "  # noqa: S608
            f"FROM payments "
            f"WHERE status = 'COMPLETED' AND created_at >= $1 AND created_at < $2{dc}",
            resolved_start,
            resolved_end,
            *device_params,
        )
        revenue_first_half = await pool.fetchrow(
            f"SELECT COALESCE(SUM(amount_cents), 0) AS total, COUNT(*) AS cnt "  # noqa: S608
            f"FROM payments "
            f"WHERE status = 'COMPLETED' AND created_at >= $1 AND created_at < $2{dc}",
            resolved_start,
            midpoint,
            *device_params,
        )
        revenue_second_half = await pool.fetchrow(
            f"SELECT COALESCE(SUM(amount_cents), 0) AS total, COUNT(*) AS cnt "  # noqa: S608
            f"FROM payments "
            f"WHERE status = 'COMPLETED' AND created_at >= $1 AND created_at < $2{dc}",
            midpoint,
            resolved_end,
            *device_params,
        )

    # ── Orders ───────────────────────────────────────────────────────────────
    orders_total = await pool.fetchval(
        f"SELECT COUNT(DISTINCT o.id) FROM orders o{device_join} "  # noqa: S608
        f"WHERE o.created_at >= $1 AND o.created_at < $2{device_clause}",
        resolved_start,
        resolved_end,
        *device_params,
    )
    orders_first_half = await pool.fetchval(
        f"SELECT COUNT(DISTINCT o.id) FROM orders o{device_join} "  # noqa: S608
        f"WHERE o.created_at >= $1 AND o.created_at < $2{device_clause}",
        resolved_start,
        midpoint,
        *device_params,
    )
    orders_second_half = await pool.fetchval(
        f"SELECT COUNT(DISTINCT o.id) FROM orders o{device_join} "  # noqa: S608
        f"WHERE o.created_at >= $1 AND o.created_at < $2{device_clause}",
        midpoint,
        resolved_end,
        *device_params,
    )

    # ── Customers ────────────────────────────────────────────────────────────
    customers_total = await pool.fetchval(
        "SELECT COUNT(*) FROM customers "
        "WHERE local_created_at >= $1 AND local_created_at < $2",
        resolved_start,
        resolved_end,
    )
    new_customers_second_half = await pool.fetchval(
        "SELECT COUNT(*) FROM customers "
        "WHERE local_created_at >= $1 AND local_created_at < $2",
        midpoint,
        resolved_end,
    )

    # ── Failed payments ───────────────────────────────────────────────────────
    if device is None:
        failed_total = await pool.fetchval(
            "SELECT COUNT(*) FROM payments "
            "WHERE status = 'FAILED' AND created_at >= $1 AND created_at < $2",
            resolved_start,
            resolved_end,
        )
        failed_first_half = await pool.fetchval(
            "SELECT COUNT(*) FROM payments "
            "WHERE status = 'FAILED' AND created_at >= $1 AND created_at < $2",
            resolved_start,
            midpoint,
        )
        failed_second_half = await pool.fetchval(
            "SELECT COUNT(*) FROM payments "
            "WHERE status = 'FAILED' AND created_at >= $1 AND created_at < $2",
            midpoint,
            resolved_end,
        )
    else:
        dc = _dev_clause(3)  # type: ignore[name-defined]
        failed_total = await pool.fetchval(
            f"SELECT COUNT(*) FROM payments "  # noqa: S608
            f"WHERE status = 'FAILED' AND created_at >= $1 AND created_at < $2{dc}",
            resolved_start,
            resolved_end,
            *device_params,
        )
        failed_first_half = await pool.fetchval(
            f"SELECT COUNT(*) FROM payments "  # noqa: S608
            f"WHERE status = 'FAILED' AND created_at >= $1 AND created_at < $2{dc}",
            resolved_start,
            midpoint,
            *device_params,
        )
        failed_second_half = await pool.fetchval(
            f"SELECT COUNT(*) FROM payments "  # noqa: S608
            f"WHERE status = 'FAILED' AND created_at >= $1 AND created_at < $2{dc}",
            midpoint,
            resolved_end,
            *device_params,
        )

    # ── Derived values ────────────────────────────────────────────────────────
    total_revenue_cents = revenue_row["total"]
    total_completed_payments = revenue_row["cnt"]
    avg_order_value_cents = (
        int(total_revenue_cents / total_completed_payments) if total_completed_payments else 0
    )

    aov_first = (
        int(revenue_first_half["total"] / revenue_first_half["cnt"])
        if revenue_first_half["cnt"]
        else 0
    )
    aov_second = (
        int(revenue_second_half["total"] / revenue_second_half["cnt"])
        if revenue_second_half["cnt"]
        else 0
    )

    return {
        "total_revenue_cents": total_revenue_cents,
        "revenue_change_pct": _pct_change(
            revenue_second_half["total"], revenue_first_half["total"]
        ),
        "total_orders": orders_total,
        "orders_change_pct": _pct_change(orders_second_half, orders_first_half),
        "avg_order_value_cents": avg_order_value_cents,
        "aov_change_pct": _pct_change(aov_second, aov_first),
        "total_customers": customers_total,
        "new_customers_this_week": new_customers_second_half,
        "failed_payments": failed_total,
        "failed_payments_change_pct": _pct_change(failed_second_half, failed_first_half),
    }


async def get_revenue_trend(
    days: int = 30,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    device: str | None = None,
) -> list[dict]:
    """Return daily revenue series.

    When start_date/end_date are provided they define the series range.
    Otherwise falls back to the last `days` days.
    Device filters directly on payments.device_name.
    """
    pool = get_pool()
    now = datetime.now(UTC)
    resolved_end = end_date or now
    resolved_start = start_date or (resolved_end - timedelta(days=days - 1))

    # Build the device clause (payments table alias is p)
    if device is None:
        device_clause = ""
        extra_params: list = []
    elif device == "unknown":
        device_clause = " AND (p.device_name IS NULL OR p.device_name = '')"
        extra_params = []
    else:
        device_clause = " AND p.device_name = $3"
        extra_params = [device]

    rows = await pool.fetch(
        f"""
        SELECT d.day::date AS day,
               COALESCE(SUM(p.amount_cents), 0) AS revenue_cents
        FROM generate_series(
            $1::timestamptz::date,
            $2::timestamptz::date,
            interval '1 day'
        ) AS d(day)
        LEFT JOIN payments p
            ON p.status = 'COMPLETED'
            AND date_trunc('day', p.created_at AT TIME ZONE 'UTC') = d.day
            {device_clause}
        GROUP BY d.day
        ORDER BY d.day
        """,  # noqa: S608
        resolved_start,
        resolved_end,
        *extra_params,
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


async def get_top_items(
    limit: int = 5,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    device: str | None = None,
) -> list[dict]:
    pool = get_pool()

    base_params: list = [limit]
    where_clauses: list[str] = ["li.name IS NOT NULL AND li.name != ''"]

    if start_date:
        base_params.append(start_date)
        where_clauses.append(f"o.created_at >= ${len(base_params)}")
    if end_date:
        base_params.append(end_date)
        where_clauses.append(f"o.created_at < ${len(base_params)}")

    device_join = ""
    if device is not None:
        device_join = (
            " LEFT JOIN payments dp ON dp.order_id = o.id AND dp.status = 'COMPLETED'"
        )
        if device == "unknown":
            where_clauses.append("(dp.device_name IS NULL OR dp.device_name = '')")
        else:
            base_params.append(device)
            where_clauses.append(f"dp.device_name = ${len(base_params)}")

    where_sql = " AND ".join(where_clauses)

    rows = await pool.fetch(
        f"""
        SELECT li.name,
               SUM(li.quantity) AS quantity_sold,
               SUM(li.total_money_cents) AS revenue_cents
        FROM order_line_items li
        JOIN orders o ON o.id = li.order_id
        {device_join}
        WHERE {where_sql}
        GROUP BY li.name
        ORDER BY revenue_cents DESC
        LIMIT $1
        """,  # noqa: S608
        *base_params,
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
