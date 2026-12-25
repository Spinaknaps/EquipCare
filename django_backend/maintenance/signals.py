import logging

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from pika.exceptions import AMQPError
from pymongo.errors import PyMongoError

from .audit import save_audit_event
from .models import MaintenanceRequest
from .producer import publish_event


logger = logging.getLogger(__name__)


@receiver(post_save, sender=MaintenanceRequest)
def maintenance_request_saved(
    sender,
    instance,
    created,
    raw=False,
    **kwargs,
):
    if raw:
        return

    if created:
        event_type = "request.created"
    else:
        event_type = "request.updated"

    request_id = instance.pk

    payload = {
        "number": instance.number,
        "equipment_id": instance.equipment_id,
        "description": instance.description,
        "priority": instance.priority,
        "status": instance.status,
    }

    event = {
        "event": event_type,
        "request_id": request_id,
        **payload,
    }

    def process_event():
        try:
            save_audit_event(
                event_type=event_type,
                request_id=request_id,
                payload=payload,
            )
        except PyMongoError:
            logger.exception(
                "Ошибка записи события аудита заявки %s",
                request_id,
            )

        try:
            publish_event(event)
        except (AMQPError, OSError):
            logger.exception(
                "Ошибка публикации события заявки %s",
                request_id,
            )

    transaction.on_commit(process_event)