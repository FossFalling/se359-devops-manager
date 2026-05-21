from fastapi.testclient import TestClient
from app.core.config import settings

def test_healthz(client: TestClient) -> None:
    response = client.get(f"{settings.API_V1_STR}/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_readyz(client: TestClient) -> None:
    response = client.get(f"{settings.API_V1_STR}/readyz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["db"] == "ok"

def test_version(client: TestClient) -> None:
    response = client.get(f"{settings.API_V1_STR}/version")
    assert response.status_code == 200
    data = response.json()
    assert "version" in data
    assert "commit_sha" in data
    assert "environment" in data

def test_deployments_endpoint(client: TestClient, superuser_token_headers: dict[str, str]) -> None:
    response = client.get(
        f"{settings.API_V1_STR}/deployments",
        headers=superuser_token_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "count" in data

def test_metrics_endpoint(client: TestClient) -> None:
    response = client.get("/metrics")
    assert response.status_code == 200
    text = response.text
    # Check that custom gauges are exposed
    assert "se359_open_incidents_count" in text
    assert "se359_open_bugs_count" in text
    assert "se359_mttr_seconds" in text
    assert "se359_deployments_count" in text
