import uuid
from fastapi.testclient import TestClient
from sqlmodel import Session
from app.core.config import settings
from app.models import Incident, IncidentStatus

def test_incident_lifecycle(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    # 1. Create a Project first
    proj_resp = client.post(
        f"{settings.API_V1_STR}/projects/",
        headers=superuser_token_headers,
        json={"name": "Incident Test Project", "description": "Project for testing incidents"},
    )
    assert proj_resp.status_code == 200
    project_id = proj_resp.json()["id"]

    # 2. Create an Incident
    inc_data = {
        "title": "Database Outage",
        "description": "Postgres is not responding to queries",
        "severity": "critical",
        "project_id": project_id,
    }
    response = client.post(
        f"{settings.API_V1_STR}/incidents/",
        headers=superuser_token_headers,
        json=inc_data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == inc_data["title"]
    assert content["description"] == inc_data["description"]
    assert content["severity"] == inc_data["severity"]
    assert content["status"] == IncidentStatus.open.value
    assert "id" in content
    assert content["opened_at"] is not None
    assert content["resolved_at"] is None
    incident_id = content["id"]

    # 3. Get Incident by ID
    get_resp = client.get(
        f"{settings.API_V1_STR}/incidents/{incident_id}",
        headers=superuser_token_headers,
    )
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == inc_data["title"]

    # 4. Update Incident
    up_resp = client.patch(
        f"{settings.API_V1_STR}/incidents/{incident_id}",
        headers=superuser_token_headers,
        json={"title": "Severe Database Outage"},
    )
    assert up_resp.status_code == 200
    assert up_resp.json()["title"] == "Severe Database Outage"

    # 5. Resolve Incident (Checking MTTR calculation)
    res_resp = client.post(
        f"{settings.API_V1_STR}/incidents/{incident_id}/resolve",
        headers=superuser_token_headers,
    )
    assert res_resp.status_code == 200
    res_content = res_resp.json()
    assert res_content["status"] == IncidentStatus.resolved.value
    assert res_content["resolved_at"] is not None

    # Try resolving again (should fail with 400)
    res_again = client.post(
        f"{settings.API_V1_STR}/incidents/{incident_id}/resolve",
        headers=superuser_token_headers,
    )
    assert res_again.status_code == 400

    # 6. Delete Incident
    del_resp = client.delete(
        f"{settings.API_V1_STR}/incidents/{incident_id}",
        headers=superuser_token_headers,
    )
    assert del_resp.status_code == 200
    assert del_resp.json()["message"] == "Incident deleted successfully"

    # Verify not found after delete
    get_again = client.get(
        f"{settings.API_V1_STR}/incidents/{incident_id}",
        headers=superuser_token_headers,
    )
    assert get_again.status_code == 404
