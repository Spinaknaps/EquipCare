import json
import os

import aio_pika


QUEUE_NAME = "maintenance_requests"


async def publish_request_created(request_data: dict) -> None:
    connection = await aio_pika.connect(
        host="127.0.0.1",
        port=5672,
        login="equipcare",
        password=os.environ["RABBITMQ_PASSWORD"],
        timeout=5,
    )

    async with connection:
        channel = await connection.channel(
            publisher_confirms=True,
        )

        await channel.declare_queue(
            QUEUE_NAME,
            durable=True,
        )

        event = {
            "event": "request.created",
            "request_id": request_data["id"],
            "equipment_id": request_data["equipment_id"],
            "description": request_data["description"],
            "priority": request_data["priority"],
            "status": request_data["status"],
        }

        message = aio_pika.Message(
            body=json.dumps(
                event,
                ensure_ascii=False,
            ).encode("utf-8"),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )

        await channel.default_exchange.publish(
            message,
            routing_key=QUEUE_NAME,
            timeout=5,
        )