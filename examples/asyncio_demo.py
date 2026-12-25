import asyncio
import time


def process_request_sync(request_id: int) -> None:
    print(f"Заявка {request_id}: начало обработки")

    time.sleep(2)

    print(f"Заявка {request_id}: обработка завершена")


def run_sync() -> None:
    for request_id in range(1, 6):
        process_request_sync(request_id)


async def process_request_async(request_id: int) -> None:
    print(f"Заявка {request_id}: начало обработки")

    await asyncio.sleep(2)

    print(f"Заявка {request_id}: обработка завершена")


async def run_async() -> None:
    tasks = [
        process_request_async(request_id)
        for request_id in range(1, 6)
    ]

    await asyncio.gather(*tasks)


def main() -> None:
    print("=== Синхронная обработка ===")

    start = time.perf_counter()

    run_sync()

    sync_time = time.perf_counter() - start

    print(f"Время выполнения: {sync_time:.2f} сек.")

    print("\n=== Асинхронная обработка ===")

    start = time.perf_counter()

    asyncio.run(run_async())

    async_time = time.perf_counter() - start

    print(f"Время выполнения: {async_time:.2f} сек.")

    print("\n=== Сравнение результатов ===")
    print(f"Синхронно: {sync_time:.2f} сек.")
    print(f"Асинхронно: {async_time:.2f} сек.")
    print(f"Ускорение: {sync_time / async_time:.2f} раз")


if __name__ == "__main__":
    main()