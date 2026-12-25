from unittest.mock import AsyncMock, MagicMock, patch

from fastapi.testclient import TestClient

from notification_service.main import app


def test_notification_health():
    connection = MagicMock()
    connection.connected.is_set.return_value = True
    connection.close = AsyncMock()

    with patch(
        "notification_service.main.start_consumer",
        new_callable=AsyncMock,
        return_value=connection,
    ):
        with TestClient(app) as client:
            response = client.get("/health")

            assert response.status_code == 200
            assert response.json()["status"] == "ok"
            assert response.json()["rabbitmq"] == "connected"
            assert (
                response.json()["service"]
                == "notification_service"
            )