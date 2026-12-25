FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY notification_service/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home appuser

COPY notification_service/ ./notification_service/

USER appuser

EXPOSE 8001

CMD ["uvicorn", "notification_service.main:app", "--host", "0.0.0.0", "--port", "8001"]