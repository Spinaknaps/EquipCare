import json
import os

from collections import deque
from datetime import datetime, timezone

import aio_pika


notifications: deque[dict] = deque(maxlen=100)


async def process_message(
    message: aio_pika.abc.AbstractIncomingMessage,
) -> None:
    async with message.process():
        data = json.loads(message.body.decode("utf-8"))

        notification = {
            "event": data["event"],
            "request_id": data["request_id"],
            "number": data["number"],
            "equipment_id": data["equipment_id"],
            "description": data["description"],
            "priority": data["priority"],
            "status": data["status"],
            "received_at": datetime.now(timezone.utc).isoformat(),
        }

        notifications.append(notification)

        print("\n=== Новое уведомление ===")
        print(f"Событие: {notification['event']}")
        print(f"Заявка: {notification['number']}")
        print(f"Описание: {notification['description']}")
        print(f"Приоритет: {notification['priority']}")
        print(f"Статус: {notification['status']}")
        print("=========================")


async def start_consumer():
    connection = await aio_pika.connect_robust(
        host=os.environ["RABBITMQ_HOST"],
        port=int(os.environ["RABBITMQ_PORT"]),
        login=os.environ["RABBITMQ_USER"],
        password=os.environ["RABBITMQ_PASSWORD"],
    )

    try:
        channel = await connection.channel()

        await channel.set_qos(prefetch_count=1)

        queue = await channel.declare_queue(
            os.environ["RABBITMQ_QUEUE"],
            durable=True,
        )

        await queue.consume(process_message)

        print("Consumer подключён к RabbitMQ")

        return connection

    except Exception:
        await connection.close()
        raise