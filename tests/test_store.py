from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
import main


def test_health():
    with TestClient(main.app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["service"] == "NEXORA"


def test_order_rejects_missing_product(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "test.db"))
    main.init_db()
    with TestClient(main.app) as client:
        response = client.post("/api/orders", json={
            "customer_email": "buyer@example.com",
            "items": [{"product_id": "missing", "quantity": 1}],
        })
        assert response.status_code == 404


def test_admin_closed_without_secret(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setattr(main, "ADMIN_API_KEY", "")
    main.init_db()
    with TestClient(main.app) as client:
        assert client.get("/api/admin/orders").status_code == 503
