import uuid
from fastapi.testclient import TestClient
from sqlmodel import Session
from app.core.config import settings
from app.models import Project

def test_create_project(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {"name": "Test Project", "description": "This is a test project"}
    response = client.post(
        f"{settings.API_V1_STR}/projects/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["name"] == data["name"]
    assert content["description"] == data["description"]
    assert "id" in content
    assert "owner_id" in content

def test_read_project(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    # First create a project
    data = {"name": "Read Test Project", "description": "Project for read test"}
    r = client.post(
        f"{settings.API_V1_STR}/projects/",
        headers=superuser_token_headers,
        json=data,
    )
    project_id = r.json()["id"]

    # Now read it
    response = client.get(
        f"{settings.API_V1_STR}/projects/{project_id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["name"] == data["name"]
    assert content["description"] == data["description"]
    assert content["id"] == project_id

def test_read_project_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    response = client.get(
        f"{settings.API_V1_STR}/projects/{uuid.uuid4()}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"

def test_update_project(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    # First create
    r = client.post(
        f"{settings.API_V1_STR}/projects/",
        headers=superuser_token_headers,
        json={"name": "Orig Name", "description": "Orig Desc"},
    )
    project_id = r.json()["id"]

    # Update
    response = client.patch(
        f"{settings.API_V1_STR}/projects/{project_id}",
        headers=superuser_token_headers,
        json={"name": "New Name", "description": "New Desc"},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["name"] == "New Name"
    assert content["description"] == "New Desc"

def test_delete_project(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    # First create
    r = client.post(
        f"{settings.API_V1_STR}/projects/",
        headers=superuser_token_headers,
        json={"name": "Delete Project", "description": "Delete me"},
    )
    project_id = r.json()["id"]

    # Delete
    response = client.delete(
        f"{settings.API_V1_STR}/projects/{project_id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Project deleted successfully"
