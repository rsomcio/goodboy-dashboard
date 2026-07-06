from datetime import UTC, datetime
from unittest.mock import AsyncMock, patch

from app.services import orders_service


def _make_fake_pool(total=2, rows=None):
    fake_pool = AsyncMock()
    fake_pool.fetchval = AsyncMock(return_value=total)
    fake_pool.fetch = AsyncMock(
        return_value=rows
        if rows is not None
        else [
            {
                "date": datetime(2026, 6, 5, tzinfo=UTC),
                "item_name": "Margherita",
                "quantity": 1.0,
                "price_cents": 1800,
                "card_brand": "VISA",
                "card_last_4": "1234",
                "card_exp_month": 6,
                "card_exp_year": 2029,
                "device_name": "iPad",
                "given_name": None,
                "family_name": None,
                "email_address": None,
                "phone_number": None,
            },
        ]
    )
    return fake_pool


async def _run_list_order_details(device=None):
    fake_pool = _make_fake_pool()

    with patch.object(orders_service, "get_pool", return_value=fake_pool):
        rows, total = await orders_service.list_order_details(
            start_date=datetime(2026, 6, 1, tzinfo=UTC),
            end_date=datetime(2026, 6, 10, tzinfo=UTC),
            device=device,
            limit=50,
            offset=0,
        )

    return rows, total, fake_pool


async def test_list_order_details_returns_rows_and_total() -> None:
    rows, total, _ = await _run_list_order_details()
    assert total == 2
    assert len(rows) == 1
    assert rows[0]["item_name"] == "Margherita"


async def test_list_order_details_passes_date_range_params() -> None:
    _, _, fake_pool = await _run_list_order_details()
    fetch_args = fake_pool.fetch.call_args.args
    # query string, start_date, end_date, limit, offset (no device filter)
    assert fetch_args[1] == datetime(2026, 6, 1, tzinfo=UTC)
    assert fetch_args[2] == datetime(2026, 6, 10, tzinfo=UTC)
    assert fetch_args[3] == 50
    assert fetch_args[4] == 0


async def test_list_order_details_with_device_filter_passes_extra_param() -> None:
    _, _, fake_pool = await _run_list_order_details(device="iPad")
    fetch_args = fake_pool.fetch.call_args.args
    # query string, start_date, end_date, device, limit, offset
    assert fetch_args[3] == "iPad"
    assert fetch_args[4] == 50
    assert fetch_args[5] == 0
    query_text = fetch_args[0]
    assert "p.device_name = $3" in query_text


async def test_list_order_details_unknown_device_filters_null_or_blank() -> None:
    _, _, fake_pool = await _run_list_order_details(device="unknown")
    query_text = fake_pool.fetch.call_args.args[0]
    assert "p.device_name IS NULL OR p.device_name = ''" in query_text
    # 'unknown' is not a bind param, so no extra positional arg beyond dates
    fetch_args = fake_pool.fetch.call_args.args
    assert fetch_args[3] == 50
    assert fetch_args[4] == 0


async def test_list_order_details_query_dedupes_payments_per_order() -> None:
    _, _, fake_pool = await _run_list_order_details()
    query_text = fake_pool.fetch.call_args.args[0]
    assert "DISTINCT ON (order_id)" in query_text
    assert "status = 'COMPLETED'" in query_text


async def test_get_order_totals_returns_expected_shape() -> None:
    fake_pool = AsyncMock()
    fake_pool.fetchrow = AsyncMock(
        return_value={
            "total_orders": 301,
            "total_sum_cents": 838085,
            "avg_order_value_cents": 2783.5,
            "total_customers": 261,
        }
    )

    with patch.object(orders_service, "get_pool", return_value=fake_pool):
        totals = await orders_service.get_order_totals(
            start_date=datetime(2026, 6, 1, tzinfo=UTC),
            end_date=datetime(2026, 6, 10, tzinfo=UTC),
        )

    assert totals == {
        "total_orders": 301,
        "total_sum_cents": 838085,
        "avg_order_value_cents": 2783,
        "total_customers": 261,
    }


async def test_get_order_totals_with_device_filter() -> None:
    fake_pool = AsyncMock()
    fake_pool.fetchrow = AsyncMock(
        return_value={
            "total_orders": 98,
            "total_sum_cents": 275008,
            "avg_order_value_cents": 2806.0,
            "total_customers": 94,
        }
    )

    with patch.object(orders_service, "get_pool", return_value=fake_pool):
        totals = await orders_service.get_order_totals(
            start_date=datetime(2026, 6, 1, tzinfo=UTC),
            end_date=datetime(2026, 6, 10, tzinfo=UTC),
            device="iPad",
        )

    assert totals["total_orders"] == 98
    assert totals["total_sum_cents"] == 275008
    fetchrow_args = fake_pool.fetchrow.call_args.args
    assert fetchrow_args[3] == "iPad"


async def test_get_top_items_for_range_returns_rows() -> None:
    fake_pool = AsyncMock()
    fake_pool.fetch = AsyncMock(
        return_value=[
            {"name": "Margherita", "quantity_sold": 12.0, "revenue_cents": 21600},
            {"name": "Pepperoni", "quantity_sold": 8.0, "revenue_cents": 14400},
        ]
    )

    with patch.object(orders_service, "get_pool", return_value=fake_pool):
        rows = await orders_service.get_top_items_for_range(
            start_date=datetime(2026, 6, 1, tzinfo=UTC),
            end_date=datetime(2026, 6, 10, tzinfo=UTC),
            limit=5,
        )

    assert len(rows) == 2
    assert rows[0]["name"] == "Margherita"
    fetch_args = fake_pool.fetch.call_args.args
    assert fetch_args[1] == datetime(2026, 6, 1, tzinfo=UTC)
    assert fetch_args[2] == datetime(2026, 6, 10, tzinfo=UTC)
    assert fetch_args[3] == 5


async def test_get_top_items_for_range_with_device_filter() -> None:
    fake_pool = AsyncMock()
    fake_pool.fetch = AsyncMock(return_value=[])

    with patch.object(orders_service, "get_pool", return_value=fake_pool):
        await orders_service.get_top_items_for_range(
            start_date=datetime(2026, 6, 1, tzinfo=UTC),
            end_date=datetime(2026, 6, 10, tzinfo=UTC),
            device="iPad",
            limit=5,
        )

    fetch_args = fake_pool.fetch.call_args.args
    assert fetch_args[3] == "iPad"
    assert fetch_args[4] == 5
    query_text = fetch_args[0]
    assert "p.device_name = $3" in query_text
