from unittest.mock import patch

import pytest
from rest_framework.test import APIClient

from maintenance.models import Equipment, MaintenanceRequest


@pytest.fixture(autouse=True)
def mock_external_services():
    with (
        patch("maintenance.signals.save_audit_event") as audit_mock,
        patch("maintenance.signals.publish_event") as producer_mock,
    ):
        yield audit_mock, producer_mock


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def equipment(db):
    return Equipment.objects.create(
        inventory_number="TEST-001",
        name="Компрессор",
        equipment_type="Пневматика",
        department="Цех №1",
        manufacture_year=2022,
        condition=Equipment.Condition.WORKING,
    )


@pytest.fixture
def maintenance_request(equipment):
    return MaintenanceRequest.objects.create(
        equipment=equipment,
        description="Проверка компрессора",
        priority=MaintenanceRequest.Priority.HIGH,
    )