FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY django_backend/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home appuser

COPY django_backend/ ./django_backend/

WORKDIR /app/django_backend

USER appuser

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000", "--noreload"]