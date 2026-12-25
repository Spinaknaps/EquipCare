from itertools import count

from aio_pika.exceptions import AMQPException
from fastapi import FastAPI, HTTPException, status

from .producer import publish_request_created
from .schemas import RequestCreate, RequestResponse


app = FastAPI(
    title="EquipCare API",
    description="Сервис заявок на обслуживание оборудования",
    version="1.0.0",
)


requests_db: dict[int, dict] = {}
request_id_generator = count(1)


@app.get("/health")
async def health_check() -> dict:
    return {"status": "ok"}


@app.get("/requests", response_model=list[RequestResponse])
async def get_requests():
    return list(requests_db.values())


@app.get("/requests/{request_id}", response_model=RequestResponse)
async def get_request(request_id: int):
    request = requests_db.get(request_id)

    if request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заявка не найдена",
        )

    return request


@app.post(
    "/requests",
    response_model=RequestResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_request(data: RequestCreate):
    request_id = next(request_id_generator)

    new_request = {
        "id": request_id,
        **data.model_dump(),
        "status": "new",
    }

    try:
        await publish_request_created(new_request)
    except (AMQPException, OSError, TimeoutError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Не удалось отправить сообщение в RabbitMQ",
        ) from exc

    requests_db[request_id] = new_request

    return new_request