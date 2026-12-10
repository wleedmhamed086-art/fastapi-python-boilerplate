from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient
import main


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setattr(main, "ADMIN_API_KEY", "test-admin-secret")
    with TestClient(main.app) as test_client:
        yield test_client


def add_product(client, price="19.99"):
    response = client.post(
        "/api/admin/products",
        headers={"X-Admin-Key": "test-admin-secret"},
        json={
            "name": "Starter Template",
            "description": "A downloadable starter resource.",
            "category": "digital",
            "product_type": "digital",
            "price": price,
            "currency": "USD",
            "supplier": "manual",
            "active": True,
        },
    )
    assert response.status_code == 201
    return response.json()["product"]


def place_order(client, product_id, key="order-key-001"):
    return client.post(
        "/api/orders",
        headers={"Idempotency-Key": key},
        json={
            "customer_email": "buyer@example.com",
            "customer_name": "Buyer",
            "items": [{"product_id": product_id, "quantity": 2}],
        },
    )


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["service"] == "NEXORA"


def test_order_uses_server_price_and_idempotency(client):
    product = add_product(client, "19.99")
    first = place_order(client, product["id"])
    second = place_order(client, product["id"])
    assert first.status_code == 201
    assert first.json()["order"]["total"] == "39.98"
    assert second.json()["replayed"] is True
    assert second.json()["order"]["reference"] == first.json()["order"]["reference"]


def test_payment_required_before_delivery_and_customer_tracking(client):
    product = add_product(client)
    order = place_order(client, product["id"], "order-key-002").json()["order"]
    ref = order["reference"]

    blocked = client.post(
        f"/api/admin/orders/{ref}/deliver",
        headers={"X-Admin-Key": "test-admin-secret"},
        json={"content": "https://files.example/download"},
    )
    assert blocked.status_code == 409

    paid = client.post(
        f"/api/admin/orders/{ref}/confirm-payment",
        headers={"X-Admin-Key": "test-admin-secret"},
    )
    assert paid.status_code == 200

    delivered = client.post(
        f"/api/admin/orders/{ref}/deliver",
        headers={"X-Admin-Key": "test-admin-secret"},
        json={"content": "Download instructions"},
    )
    assert delivered.status_code == 200

    tracked = client.get(f"/api/orders/{ref}", params={"email": "buyer@example.com"})
    assert tracked.status_code == 200
    assert tracked.json()["delivery"]["content"] == "Download instructions"


def test_admin_closed_without_secret(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "closed.db"))
    monkeypatch.setattr(main, "ADMIN_API_KEY", "")
    with TestClient(main.app) as test_client:
        assert test_client.get("/api/admin/orders").status_code == 503


def test_storefront_and_admin_pages(client):
    assert client.get("/").status_code == 200
    assert client.get("/admin").status_code == 200
