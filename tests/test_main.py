from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_list_and_create_task():
    res = client.get("/tasks")
    assert res.status_code == 200
    assert isinstance(res.json(), list)

    create_res = client.post("/tasks", json={"title": "Write CI pipeline", "completed": False})
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["title"] == "Write CI pipeline"

    get_res = client.get(f"/tasks/{created['id']}")
    assert get_res.status_code == 200

    del_res = client.delete(f"/tasks/{created['id']}")
    assert del_res.status_code == 200

def test_metrics():
    res = client.get("/metrics")
    assert res.status_code == 200
    assert "http_requests_total" in res.text
