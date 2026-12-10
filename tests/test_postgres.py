from __future__ import annotations

import os
from fastapi.testclient import TestClient
import pytest
import main


@pytest.mark.skipif(not os.getenv("NEXORA_TEST_POSTGRES_URL"), reason="PostgreSQL integration URL is not configured")
def test_postgres_order_round_trip(monkeypatch):
    monkeypatch.setattr(main, "DB_URL", os.environ["NEXORA_TEST_POSTGRES_URL"])
    monkeypatch.setattr(main, "ADMIN_API_KEY", "postgres-test-admin")
    with TestClient(main.app) as client:
        created = client.post(
            "/api/admin/products",
            headers={"X-Admin-Key": "postgres-test-admin"},
            json={
                "name": "Postgres Integration Product",
                "category": "digital",
                "price": "7.50",
                "currency": "USD",
                "active": True,
            },
        )
        assert created.status_code == 201
        product_id = created.json()["product"]["id"]
        order = client.post(
            "/api/orders",
            headers={"Idempotency-Key": "postgres-integration-order"},
            json={
                "customer_email": "postgres@example.com",
                "items": [{"product_id": product_id, "quantity": 2}],
            },
        )
        assert order.status_code == 201
        assert order.json()["order"]["total"] == "15.00"
        tracked = client.get(
            f"/api/orders/{order.json()['order']['reference']}",
            params={"email": "postgres@example.com"},
        )
        assert tracked.status_code == 200
        assert tracked.json()["items"][0]["quantity"] == 2
