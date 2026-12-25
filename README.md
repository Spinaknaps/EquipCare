# EquipCare

![CI](https://github.com/Spinaknaps/EquipCare/actions/workflows/tests.yml/badge.svg)

Система управления техническим обслуживанием оборудования.

EquipCare позволяет вести учёт оборудования, создавать заявки на обслуживание,
управлять их жизненным циклом, сохранять историю изменений и передавать
события отдельному сервису уведомлений.

Учебный backend-проект с использованием Django REST Framework, FastAPI,
RabbitMQ, MongoDB и Docker Compose.

## Содержание

- [Возможности](#возможности)
- [Технологии](#технологии)
- [Архитектура](#архитектура)
- [Структура проекта](#структура-проекта)
- [Установка и запуск](#установка-и-запуск)
- [REST API](#rest-api)
- [События RabbitMQ](#события-rabbitmq)
- [Тестирование](#тестирование)
- [CI/CD](#cicd)
- [Управление контейнерами](#управление-контейнерами)
- [Ограничения](#ограничения)
- [Планы развития](#планы-развития)

## Возможности

- Учёт оборудования и его технического состояния.
- Создание и редактирование заявок на обслуживание.
- Автоматическая генерация номеров заявок.
- Управление статусами и приоритетами.
- Проверка входящих данных.
- Фильтрация заявок по статусу и приоритету.
- Администрирование через Django Admin.
- Хранение истории изменений в MongoDB.
- Передача событий через RabbitMQ.
- Асинхронная обработка уведомлений.
- Автоматическое тестирование.
- Запуск сервисов через Docker Compose.

## Технологии

| Технология | Назначение |
|---|---|
| Python 3.14 | Основной язык программирования |
| Django | Основной backend |
| Django REST Framework | REST API и сериализация |
| FastAPI | Сервис уведомлений |
| Pydantic | Валидация данных |
| SQLite | Хранение оборудования и заявок |
| MongoDB | Журнал аудита |
| RabbitMQ | Брокер сообщений |
| Pika | Синхронная публикация событий |
| aio-pika | Асинхронное получение событий |
| PyMongo | Взаимодействие с MongoDB |
| Uvicorn | ASGI-сервер |
| Pytest | Автоматическое тестирование |
| Docker | Контейнеризация |
| Docker Compose | Управление сервисами |
| GitHub Actions | Непрерывная интеграция |

## Архитектура

```mermaid
flowchart TD
    User[Пользователь] --> Django[Django REST API]

    Django --> SQLite[(SQLite)]
    Django --> Signals[Django Signals]

    Signals --> MongoDB[(MongoDB)]
    Signals --> Producer[RabbitMQ Producer]

    Producer --> RabbitMQ[RabbitMQ]

    RabbitMQ --> Consumer[Async Consumer]

    subgraph Notification Service
        Consumer --> Notifications[Уведомления]
        Notifications --> FastAPI[FastAPI]
    end
```

### Django Backend

Основной сервис системы отвечает за следующие операции.

- Управление оборудованием.
- Создание и обработка заявок.
- Выполнение бизнес-правил.
- Сохранение основных данных.
- Формирование событий.

### MongoDB

Хранит историю создания и изменения заявок в коллекции
`audit_events`.

### RabbitMQ

Обеспечивает передачу событий между Django Backend
и Notification Service через очередь `maintenance_requests`.

### Notification Service

Асинхронный сервис на FastAPI получает события из RabbitMQ,
подтверждает их обработку и предоставляет API для просмотра
последних уведомлений.

## Структура проекта

```text
EquipCare/
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── django_backend/
│   ├── config/
│   ├── maintenance/
│   │   ├── migrations/
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── audit.py
│   │   ├── models.py
│   │   ├── producer.py
│   │   ├── serializers.py
│   │   ├── signals.py
│   │   └── views.py
│   ├── Dockerfile
│   ├── manage.py
│   └── requirements.txt
│
├── notification_service/
│   ├── __init__.py
│   ├── consumer.py
│   ├── main.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── examples/
│   ├── early/
│   ├── fastapi_demo/
│   └── asyncio_demo.py
│
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_events.py
│   ├── test_models.py
│   └── test_notifications.py
│
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
└── README.md
```

В директории `examples` находятся учебные реализации отдельных
этапов разработки проекта.

## Установка и запуск

### Требования

- Git
- Docker Engine или Docker Desktop
- Docker Compose v2
- Python 3.14 для локального запуска тестов и генерации ключей

Команды ниже приведены для Windows PowerShell.

### 1. Клонирование репозитория

```powershell
git clone https://github.com/Spinaknaps/EquipCare.git
cd EquipCare
```

Замените `USERNAME` на имя владельца репозитория.

### 2. Настройка окружения

Создайте файл `.env` на основе шаблона.

```powershell
Copy-Item .env.example .env
```

Сгенерируйте секретный ключ Django и пароль RabbitMQ.

```powershell
$djangoKey = python -c "import secrets; print(secrets.token_urlsafe(64))"
```

```powershell
$rabbitPassword = [guid]::NewGuid().ToString("N")
```

Запишите значения в файл окружения.

```powershell
(Get-Content .env.example) -replace '^DJANGO_SECRET_KEY=.*$', "DJANGO_SECRET_KEY=$djangoKey" -replace '^RABBITMQ_PASSWORD=.*$', "RABBITMQ_PASSWORD=$rabbitPassword" | Set-Content -Encoding ascii .env
```

Не публикуйте файл `.env` в системе контроля версий.

При повторном запуске существующего проекта сохраняйте ранее
созданные ключи и пароли.

### 3. Создание директории для SQLite

```powershell
New-Item -ItemType Directory -Path storage\django -Force
```

### 4. Сборка и запуск

```powershell
docker compose up -d --build
```

Миграции Django применяются автоматически при запуске контейнера.

Проверка состояния сервисов:

```powershell
docker compose ps
```

### 5. Создание администратора

```powershell
docker compose exec django python manage.py createsuperuser
```

### 6. Доступные сервисы

| Сервис | Адрес |
|---|---|
| Django Admin | http://127.0.0.1:8000/admin/ |
| Django REST API | http://127.0.0.1:8000/api/ |
| Оборудование | http://127.0.0.1:8000/api/equipment/ |
| Заявки | http://127.0.0.1:8000/api/requests/ |
| FastAPI Swagger | http://127.0.0.1:8001/docs |
| Health Check | http://127.0.0.1:8001/health |
| Уведомления | http://127.0.0.1:8001/notifications |
| RabbitMQ Management | http://127.0.0.1:15672/ |
| MongoDB | mongodb://127.0.0.1:27017/ |

Для входа в RabbitMQ Management используйте значения
`RABBITMQ_USER` и `RABBITMQ_PASSWORD` из файла `.env`.

## REST API

### Оборудование

| Метод | Endpoint | Описание |
|---|---|---|
| GET | `/api/equipment/` | Список оборудования |
| POST | `/api/equipment/` | Создание оборудования |
| GET | `/api/equipment/{id}/` | Получение оборудования |
| PUT | `/api/equipment/{id}/` | Полное обновление |
| PATCH | `/api/equipment/{id}/` | Частичное обновление |
| DELETE | `/api/equipment/{id}/` | Удаление оборудования |

### Пример создания оборудования

`POST /api/equipment/`

```json
{
    "inventory_number": "EQ-001",
    "name": "Промышленный компрессор",
    "equipment_type": "Пневматика",
    "department": "Цех №1",
    "manufacture_year": 2023,
    "condition": "needs_repair"
}
```

### Состояния оборудования

| Значение | Описание |
|---|---|
| working | Работает |
| needs_repair | Требует ремонта |
| in_repair | В ремонте |
| decommissioned | Списано |

### Заявки на обслуживание

| Метод | Endpoint | Описание |
|---|---|---|
| GET | `/api/requests/` | Список заявок |
| POST | `/api/requests/` | Создание заявки |
| GET | `/api/requests/{id}/` | Получение заявки |
| PUT | `/api/requests/{id}/` | Полное обновление |
| PATCH | `/api/requests/{id}/` | Частичное обновление |
| DELETE | `/api/requests/{id}/` | Удаление заявки |
| POST | `/api/requests/{id}/start/` | Взять в работу |
| POST | `/api/requests/{id}/complete/` | Завершить |
| POST | `/api/requests/{id}/cancel/` | Отменить |
| POST | `/api/requests/{id}/change-priority/` | Изменить приоритет |

### Пример создания заявки

`POST /api/requests/`

```json
{
    "equipment_id": 1,
    "description": "Компрессор теряет давление",
    "priority": "high"
}
```

Используйте идентификатор существующего оборудования.

Номер заявки, статус и даты формируются автоматически.

### Приоритеты

| Значение | Описание |
|---|---|
| low | Низкий |
| medium | Средний |
| high | Высокий |
| critical | Критический |

### Жизненный цикл заявки

```mermaid
stateDiagram-v2
    [*] --> new

    new --> in_progress
    new --> cancelled

    in_progress --> completed
    in_progress --> cancelled

    completed --> [*]
    cancelled --> [*]
```

| Статус | Описание |
|---|---|
| new | Новая |
| in_progress | В работе |
| completed | Завершена |
| cancelled | Отменена |

### Фильтрация

```http
GET /api/requests/?status=new
```

```http
GET /api/requests/?priority=critical
```

```http
GET /api/requests/?status=new&priority=high
```

### Изменение приоритета

`POST /api/requests/1/change-priority/`

```json
{
    "priority": "critical"
}
```

### API уведомлений

| Метод | Endpoint | Описание |
|---|---|---|
| GET | `/health` | Проверка состояния сервиса |
| GET | `/notifications` | Последние уведомления |
| GET | `/notifications/{request_id}` | Уведомления конкретной заявки |

## События RabbitMQ

При создании или изменении заявки Django формирует событие
и публикует его в очереди `maintenance_requests`.

Поддерживаемые события:

- `request.created`
- `request.updated`

Пример сообщения:

```json
{
    "event": "request.created",
    "request_id": 1,
    "number": "REQ-A7F32B91C4D8",
    "equipment_id": 1,
    "description": "Компрессор теряет давление",
    "priority": "high",
    "status": "new"
}
```

Consumer получает сообщение, формирует уведомление и подтверждает
успешную обработку через ACK.

### Проверка очереди

```powershell
docker compose exec rabbitmq rabbitmqctl list_queues name messages_ready messages_unacknowledged consumers
```

### Проверка журнала аудита MongoDB

```powershell
docker compose exec mongo mongosh equipcare --quiet --eval "db.audit_events.countDocuments()"
```

## Тестирование

Для запуска автоматических тестов создайте виртуальное окружение.

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

Установите зависимости.

```powershell
python -m pip install -r requirements.txt
```

Убедитесь, что файл `.env` создан и содержит необходимые настройки.

Запустите тесты.

```powershell
python -m pytest
```

### Покрываемые сценарии

| № | Сценарий |
|---|---|
| 1 | Создание заявки |
| 2 | Перевод заявки в работу |
| 3 | Завершение заявки |
| 4 | Запрет завершения отменённой заявки |
| 5 | Создание заявки через REST API |
| 6 | Запрет пустого описания |
| 7 | Проверка приоритета |
| 8 | Получение заявки по ID |
| 9 | Проверка FastAPI Health Check |
| 10 | Формирование события RabbitMQ |

Для изоляции тестов используются отдельная тестовая база Django
и Mock-объекты внешних сервисов.

Запуск MongoDB и RabbitMQ для выполнения текущих автоматических
тестов не требуется.

## CI/CD

В проекте настроена непрерывная интеграция через GitHub Actions.

Файл конфигурации:

```text
.github/workflows/tests.yml
```

При отправке изменений GitHub Actions выполняет следующие операции:

1. Получение исходного кода.
2. Установка Python.
3. Установка зависимостей.
4. Проверка конфигурации Django.
5. Проверка миграций.
6. Запуск автоматических тестов.

## Управление контейнерами

### Запуск

```powershell
docker compose up -d
```

### Пересборка после изменения кода

```powershell
docker compose up -d --build
```

### Состояние сервисов

```powershell
docker compose ps
```

### Просмотр журналов

```powershell
docker compose logs -f django
```

```powershell
docker compose logs -f notification
```

### Django Shell

```powershell
docker compose exec django python manage.py shell
```

### Остановка

```powershell
docker compose stop
```

### Остановка и удаление контейнеров

```powershell
docker compose down
```

Постоянные данные SQLite, MongoDB и RabbitMQ сохраняются
при обычном выполнении `docker compose down`.

Не используйте параметр `-v`, если необходимо сохранить
именованные тома Docker.

## Ограничения

Проект предназначен для обучения и локального развёртывания.

- Основные данные хранятся в SQLite.
- Django запускается через сервер разработки.
- API не имеет полноценной системы разграничения прав доступа.
- MongoDB используется в локальной конфигурации без авторизации.
- Notification Service хранит последние 100 уведомлений в памяти.
- Список уведомлений очищается при перезапуске сервиса.
- При недоступности RabbitMQ или MongoDB отдельные события могут быть потеряны.
- Уведомления выводятся в журнал и доступны через API.
- Автоматическое развёртывание на удалённом сервере не настроено.

## Планы развития

- [ ] Переход с SQLite на PostgreSQL.
- [ ] JWT-аутентификация.
- [ ] Разграничение прав пользователей.
- [ ] Повторная отправка событий при сбоях.
- [ ] Реализация Transactional Outbox.
- [ ] Постоянное хранение уведомлений.
- [ ] Уведомления через Telegram и электронную почту.
- [ ] Мониторинг через Prometheus и Grafana.
- [ ] Интеграционные тесты внешних сервисов.
- [ ] Развёртывание с использованием Gunicorn и Nginx.
- [ ] Разработка пользовательского интерфейса.