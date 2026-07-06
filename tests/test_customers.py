"""Tests for the customers API endpoints."""

from datetime import UTC, datetime
from unittest.mock import AsyncMock

_FAKE_CUSTOMER = {
    "id": "cust-001",
    "given_name": "Jane",
    "family_name": "Smith",
    "email_address": "jane@example.com",
    "phone_number": "555-1234",
    "company_name": "Goodboy HQ",
    "local_created_at": datetime(2024, 1, 15, tzinfo=UTC),
    "is_active": True,
}

_FAKE_ORDER = {
    "id": "order-001",
    "created_at": datetime(2024, 6, 1, tzinfo=UTC),
    "total_money_cents": 2844,
    "state": "COMPLETED",
    "item_count": 2,
}


def test_customers_list_no_search(client, monkeypatch) -> None:
    from app.routes import customers as customers_routes

    captured = {}

    async def fake_list_customers(limit=50, offset=0, search=None):
        captured["search"] = search
        captured["limit"] = limit
        captured["offset"] = offset
        return ([_FAKE_CUSTOMER], 1)

    monkeypatch.setattr(customers_routes, "list_customers", fake_list_customers)

    resp = client.get("/api/customers")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 1
    assert body["items"][0]["email_address"] == "jane@example.com"
    assert captured["search"] is None


def test_customers_list_with_search(client, monkeypatch) -> None:
    from app.routes import customers as customers_routes

    captured = {}

    async def fake_list_customers(limit=50, offset=0, search=None):
        captured["search"] = search
        return ([], 0)

    monkeypatch.setattr(customers_routes, "list_customers", fake_list_customers)

    resp = client.get("/api/customers", params={"search": "jane"})
    assert resp.status_code == 200
    assert captured["search"] == "jane"


def test_customers_list_pagination(client, monkeypatch) -> None:
    from app.routes import customers as customers_routes

    captured = {}

    async def fake_list_customers(limit=50, offset=0, search=None):
        captured["limit"] = limit
        captured["offset"] = offset
        return ([], 0)

    monkeypatch.setattr(customers_routes, "list_customers", fake_list_customers)

    resp = client.get("/api/customers", params={"limit": 25, "offset": 50})
    assert resp.status_code == 200
    assert captured["limit"] == 25
    assert captured["offset"] == 50


def test_customer_detail_found(client, monkeypatch) -> None:
    from app.routes import customers as customers_routes

    detail = {
        **_FAKE_CUSTOMER,
        "orders": [_FAKE_ORDER],
        "total_spend_cents": 2844,
    }

    monkeypatch.setattr(
        customers_routes,
        "get_customer_detail",
        AsyncMock(return_value=detail),
    )

    resp = client.get("/api/customers/cust-001")
    assert resp.status_code == 200
    body = resp.json()
    assert body["id"] == "cust-001"
    assert body["email_address"] == "jane@example.com"
    assert body["total_spend_cents"] == 2844
    assert len(body["orders"]) == 1
    assert body["orders"][0]["id"] == "order-001"
    assert body["orders"][0]["item_count"] == 2


def test_customer_detail_not_found(client, monkeypatch) -> None:
    from app.routes import customers as customers_routes

    monkeypatch.setattr(
        customers_routes,
        "get_customer_detail",
        AsyncMock(return_value=None),
    )

    resp = client.get("/api/customers/does-not-exist")
    assert resp.status_code == 404


def test_customers_requires_auth(unauthed_client) -> None:
    resp = unauthed_client.get("/api/customers")
    assert resp.status_code == 401


def test_customer_detail_requires_auth(unauthed_client) -> None:
    resp = unauthed_client.get("/api/customers/cust-001")
    assert resp.status_code == 401
