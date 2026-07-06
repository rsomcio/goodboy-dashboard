def test_health(client) -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_version(client) -> None:
    resp = client.get("/api/version")
    assert resp.status_code == 200
    assert resp.json() == {"version": "test", "commit": "test"}


def test_dashboard_stats(client, monkeypatch) -> None:
    from app.routes import dashboard as dashboard_routes

    async def fake_get_stats(start_date=None, end_date=None, device=None):
        return {
            "total_revenue_cents": 736218,
            "revenue_change_pct": -63.0,
            "total_orders": 301,
            "orders_change_pct": -63.1,
            "avg_order_value_cents": 2495,
            "aov_change_pct": 9.4,
            "total_customers": 1034,
            "new_customers_this_week": 12,
            "failed_payments": 1,
            "failed_payments_change_pct": None,
        }

    monkeypatch.setattr(dashboard_routes, "get_stats", fake_get_stats)

    resp = client.get("/api/dashboard/stats")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_revenue_cents"] == 736218
    assert body["total_customers"] == 1034
    assert body["failed_payments_change_pct"] is None


def test_dashboard_stats_with_filters(client, monkeypatch) -> None:
    from app.routes import dashboard as dashboard_routes

    captured = {}

    async def fake_get_stats(start_date=None, end_date=None, device=None):
        captured["start_date"] = start_date
        captured["end_date"] = end_date
        captured["device"] = device
        return {
            "total_revenue_cents": 100000,
            "revenue_change_pct": None,
            "total_orders": 50,
            "orders_change_pct": None,
            "avg_order_value_cents": 2000,
            "aov_change_pct": None,
            "total_customers": 30,
            "new_customers_this_week": 5,
            "failed_payments": 0,
            "failed_payments_change_pct": None,
        }

    monkeypatch.setattr(dashboard_routes, "get_stats", fake_get_stats)

    resp = client.get(
        "/api/dashboard/stats",
        params={"start_date": "2026-06-01T00:00:00Z", "end_date": "2026-06-30T00:00:00Z", "device": "iPad"},
    )
    assert resp.status_code == 200
    assert captured["device"] == "iPad"
    assert captured["start_date"] is not None
    assert captured["end_date"] is not None


def test_dashboard_top_items(client, monkeypatch) -> None:
    from app.routes import dashboard as dashboard_routes

    async def fake_get_top_items(limit: int = 5, start_date=None, end_date=None, device=None):
        return [{"name": "Margherita", "quantity_sold": 71.0, "revenue_cents": 137517}]

    monkeypatch.setattr(dashboard_routes, "get_top_items", fake_get_top_items)

    resp = client.get("/api/dashboard/top-items")
    assert resp.status_code == 200
    body = resp.json()
    assert body[0]["name"] == "Margherita"


def test_dashboard_top_items_with_filters(client, monkeypatch) -> None:
    from app.routes import dashboard as dashboard_routes

    captured = {}

    async def fake_get_top_items(limit: int = 5, start_date=None, end_date=None, device=None):
        captured["device"] = device
        captured["start_date"] = start_date
        return []

    monkeypatch.setattr(dashboard_routes, "get_top_items", fake_get_top_items)

    resp = client.get("/api/dashboard/top-items", params={"device": "iPad"})
    assert resp.status_code == 200
    assert captured["device"] == "iPad"


def test_order_not_found(client, monkeypatch) -> None:
    from app.routes import orders as orders_routes

    async def fake_get_order(order_id: str):
        return None

    monkeypatch.setattr(orders_routes, "get_order", fake_get_order)

    resp = client.get("/api/orders/does-not-exist")
    assert resp.status_code == 404


def test_order_details_defaults(client, monkeypatch) -> None:
    from app.routes import orders as orders_routes

    captured = {}

    async def fake_list_order_details(start_date, end_date, device=None, limit=50, offset=0):
        captured["start_date"] = start_date
        captured["end_date"] = end_date
        captured["device"] = device
        captured["limit"] = limit
        captured["offset"] = offset
        return (
            [
                {
                    "date": None,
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
                }
            ],
            1,
        )

    monkeypatch.setattr(orders_routes, "list_order_details", fake_list_order_details)

    resp = client.get("/api/orders/details")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 1
    assert body["items"][0]["item_name"] == "Margherita"
    # no explicit range provided -> route resolves sane defaults, not None
    assert captured["start_date"] is not None
    assert captured["end_date"] is not None
    assert captured["device"] is None


def test_order_details_with_explicit_range(client, monkeypatch) -> None:
    from app.routes import orders as orders_routes

    captured = {}

    async def fake_list_order_details(start_date, end_date, device=None, limit=50, offset=0):
        captured["start_date"] = start_date
        captured["end_date"] = end_date
        return [], 0

    monkeypatch.setattr(orders_routes, "list_order_details", fake_list_order_details)

    resp = client.get(
        "/api/orders/details",
        params={"start_date": "2026-06-01T00:00:00Z", "end_date": "2026-06-10T00:00:00Z"},
    )
    assert resp.status_code == 200
    assert captured["start_date"].isoformat() == "2026-06-01T00:00:00+00:00"
    assert captured["end_date"].isoformat() == "2026-06-10T00:00:00+00:00"


def test_order_details_with_device_filter(client, monkeypatch) -> None:
    from app.routes import orders as orders_routes

    captured = {}

    async def fake_list_order_details(start_date, end_date, device=None, limit=50, offset=0):
        captured["device"] = device
        return [], 0

    monkeypatch.setattr(orders_routes, "list_order_details", fake_list_order_details)

    resp = client.get("/api/orders/details", params={"device": "iPad"})
    assert resp.status_code == 200
    assert captured["device"] == "iPad"


def test_order_totals_defaults(client, monkeypatch) -> None:
    from app.routes import orders as orders_routes

    captured = {}

    async def fake_get_order_totals(start_date, end_date, device=None):
        captured["start_date"] = start_date
        captured["end_date"] = end_date
        captured["device"] = device
        return {
            "total_orders": 301,
            "total_sum_cents": 838085,
            "avg_order_value_cents": 2783,
            "total_customers": 261,
        }

    monkeypatch.setattr(orders_routes, "get_order_totals", fake_get_order_totals)

    resp = client.get("/api/orders/totals")
    assert resp.status_code == 200
    body = resp.json()
    assert body == {
        "total_orders": 301,
        "total_sum_cents": 838085,
        "avg_order_value_cents": 2783,
        "total_customers": 261,
    }
    assert captured["device"] is None


def test_order_totals_with_device_filter(client, monkeypatch) -> None:
    from app.routes import orders as orders_routes

    captured = {}

    async def fake_get_order_totals(start_date, end_date, device=None):
        captured["device"] = device
        return {
            "total_orders": 98,
            "total_sum_cents": 275008,
            "avg_order_value_cents": 2806,
            "total_customers": 94,
        }

    monkeypatch.setattr(orders_routes, "get_order_totals", fake_get_order_totals)

    resp = client.get("/api/orders/totals", params={"device": "iPad"})
    assert resp.status_code == 200
    assert resp.json()["total_orders"] == 98
    assert captured["device"] == "iPad"


def test_order_top_items_defaults(client, monkeypatch) -> None:
    from app.routes import orders as orders_routes

    captured = {}

    async def fake_get_top_items_for_range(start_date, end_date, device=None, limit=5):
        captured["start_date"] = start_date
        captured["end_date"] = end_date
        captured["device"] = device
        captured["limit"] = limit
        return [{"name": "Margherita", "quantity_sold": 12.0, "revenue_cents": 21600}]

    monkeypatch.setattr(orders_routes, "get_top_items_for_range", fake_get_top_items_for_range)

    resp = client.get("/api/orders/top-items")
    assert resp.status_code == 200
    body = resp.json()
    assert body[0]["name"] == "Margherita"
    assert captured["device"] is None
    assert captured["limit"] == 5


def test_order_top_items_with_device_filter(client, monkeypatch) -> None:
    from app.routes import orders as orders_routes

    captured = {}

    async def fake_get_top_items_for_range(start_date, end_date, device=None, limit=5):
        captured["device"] = device
        return []

    monkeypatch.setattr(orders_routes, "get_top_items_for_range", fake_get_top_items_for_range)

    resp = client.get("/api/orders/top-items", params={"device": "iPad", "limit": 3})
    assert resp.status_code == 200
    assert captured["device"] == "iPad"
