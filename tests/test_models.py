import pytest

from django.core.exceptions import ValidationError

from maintenance.models import MaintenanceRequest


@pytest.mark.django_db
def test_create_request(equipment):
    request = MaintenanceRequest.objects.create(
        equipment=equipment,
        description="Ремонт компрессора",
        priority="high",
    )

    assert request.id is not None
    assert request.number.startswith("REQ-")
    assert request.status == "new"
    assert request.priority == "high"


@pytest.mark.django_db
def test_start_request(maintenance_request):
    maintenance_request.start()
    maintenance_request.refresh_from_db()

    assert maintenance_request.status == "in_progress"


@pytest.mark.django_db
def test_complete_request(maintenance_request):
    maintenance_request.start()
    maintenance_request.complete()
    maintenance_request.refresh_from_db()

    assert maintenance_request.status == "completed"


@pytest.mark.django_db
def test_cannot_complete_cancelled_request(maintenance_request):
    maintenance_request.cancel()

    with pytest.raises(ValidationError):
        maintenance_request.complete()

    maintenance_request.refresh_from_db()

    assert maintenance_request.status == "cancelled"