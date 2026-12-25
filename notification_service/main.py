from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status

from .consumer import notifications, start_consumer


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


@asynccontextmanager
async def lifespan(app: FastAPI):
    connection = await start_consumer()

    app.state.rabbitmq_connection = connection

    print("Notification Service запущен")

    try:
        yield
    finally:
        await connection.close()
        print("Notification Service остановлен")


app = FastAPI(
    title="EquipCare Notification Service",
    description="Сервис уведомлений о событиях заявок",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health_check() -> dict:
    connection = app.state.rabbitmq_connection

    if not connection.connected.is_set():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Нет подключения к RabbitMQ",
        )

    return {
        "status": "ok",
        "service": "notification_service",
        "rabbitmq": "connected",
        "notifications_count": len(notifications),
    }


@app.get("/notifications")
async def get_notifications() -> list[dict]:
    return list(notifications)


@app.get("/notifications/{request_id}")
async def get_request_notifications(
    request_id: int,
) -> list[dict]:
    result = [
        notification
        for notification in notifications
        if notification["request_id"] == request_id
    ]

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Уведомления не найдены",
        )

    return result