import pytest

from rest_framework import status


@pytest.mark.django_db
def test_create_request_api(api_client, equipment):
    data = {
        "equipment_id": equipment.id,
        "description": "Ремонт оборудования",
        "priority": "high",
    }

    response = api_client.post(
        "/api/requests/",
        data,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["status"] == "new"
    assert response.data["priority"] == "high"
    assert response.data["number"].startswith("REQ-")


@pytest.mark.django_db
def test_empty_description(api_client, equipment):
    data = {
        "equipment_id": equipment.id,
        "description": "   ",
        "priority": "high",
    }

    response = api_client.post(
        "/api/requests/",
        data,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "description" in response.data


@pytest.mark.django_db
def test_invalid_priority(api_client, equipment):
    data = {
        "equipment_id": equipment.id,
        "description": "Ремонт оборудования",
        "priority": "urgent",
    }

    response = api_client.post(
        "/api/requests/",
        data,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "priority" in response.data


@pytest.mark.django_db
def test_get_request_by_id(api_client, maintenance_request):
    response = api_client.get(
        f"/api/requests/{maintenance_request.id}/"
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == maintenance_request.id
    assert response.data["number"] == maintenance_request.number