import asyncio
import json
import os

import aio_pika


QUEUE_NAME = "maintenance_requests"


async def process_message(
    message: aio_pika.abc.AbstractIncomingMessage,
) -> None:
    async with message.process():
        data = json.loads(message.body.decode("utf-8"))

        print("\n=== Получено новое сообщение ===")
        print(f"Событие: {data['event']}")
        print(f"Номер заявки: {data['request_id']}")
        print(f"ID оборудования: {data['equipment_id']}")
        print(f"Описание: {data['description']}")
        print(f"Приоритет: {data['priority']}")
        print(f"Статус: {data['status']}")

        await asyncio.sleep(2)

        print("Заявка успешно обработана")


async def main() -> None:
    connection = await aio_pika.connect_robust(
        host="127.0.0.1",
        port=5672,
        login="equipcare",
        password=os.environ["RABBITMQ_PASSWORD"],
    )

    async with connection:
        channel = await connection.channel()

        await channel.set_qos(prefetch_count=1)

        queue = await channel.declare_queue(
            QUEUE_NAME,
            durable=True,
        )

        print("Consumer запущен")
        print("Ожидание сообщений...")

        async with queue.iterator() as queue_iterator:
            async for message in queue_iterator:
                await process_message(message)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nConsumer остановлен")