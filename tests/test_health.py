def test_health_status(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_health_cache_control(client):
    response = client.get("/api/health")

    assert response.headers["cache-control"] == "no-store"


def test_health_rejects_post(client):
    response = client.post("/api/health")

    assert response.status_code == 405
