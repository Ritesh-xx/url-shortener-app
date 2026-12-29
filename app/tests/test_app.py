
def test_homepage_loads(client):
    response = client.get("/")

    assert response.status_code == 200


def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200
