import pytest
from app import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_home(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"CloudCart" in res.data

def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "healthy"

def test_create_shipment(client):
    res = client.post("/api/shipments", json={
        "sender_name": "Test Corp",
        "destination": "Bandung, ID",
        "weight_kg": 2.5,
        "shipping_tier": "EXPRESS_AIR"
    })
    assert res.status_code == 201
    assert res.get_json()["status"] == "success"

def test_get_shipments(client):
    res = client.get("/api/shipments")
    assert res.status_code == 200
    assert len(res.get_json()["shipments"]) >= 2
