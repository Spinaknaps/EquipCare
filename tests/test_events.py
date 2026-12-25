import pytest

from maintenance.models import MaintenanceRequest


@pytest.mark.django_db
def test_request_created_event(
    equipment,
    mock_external_services,
    django_capture_on_commit_callbacks,
):
    audit_mock, producer_mock = mock_external_services

    with django_capture_on_commit_callbacks(execute=True):
        request = MaintenanceRequest.objects.create(
            equipment=equipment,
            description="Проверка события",
            priority="critical",
        )

    producer_mock.assert_called_once()

    event = producer_mock.call_args.args[0]

    assert event["event"] == "request.created"
    assert event["request_id"] == request.id
    assert event["number"] == request.number
    assert event["equipment_id"] == equipment.id
    assert event["priority"] == "critical"
    assert event["status"] == "new"

    audit_mock.assert_called_once()