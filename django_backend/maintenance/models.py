import uuid

from django.core.exceptions import ValidationError
from django.db import models


class Equipment(models.Model):
    class Condition(models.TextChoices):
        WORKING = "working", "Работает"
        NEEDS_REPAIR = "needs_repair", "Требует ремонта"
        IN_REPAIR = "in_repair", "В ремонте"
        DECOMMISSIONED = "decommissioned", "Списано"

    inventory_number = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    equipment_type = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    manufacture_year = models.PositiveIntegerField()

    condition = models.CharField(
        max_length=30,
        choices=Condition.choices,
        default=Condition.WORKING,
    )

    def __str__(self):
        return f"{self.inventory_number} — {self.name}"

    def needs_repair(self) -> bool:
        return self.condition in {
            self.Condition.NEEDS_REPAIR,
            self.Condition.IN_REPAIR,
        }


class MaintenanceRequest(models.Model):
    class Priority(models.TextChoices):
        LOW = "low", "Низкий"
        MEDIUM = "medium", "Средний"
        HIGH = "high", "Высокий"
        CRITICAL = "critical", "Критический"

    class Status(models.TextChoices):
        NEW = "new", "Новая"
        IN_PROGRESS = "in_progress", "В работе"
        COMPLETED = "completed", "Завершена"
        CANCELLED = "cancelled", "Отменена"

    number = models.CharField(
        max_length=30,
        unique=True,
        blank=True,
    )

    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.PROTECT,
        related_name="maintenance_requests",
    )

    description = models.TextField()

    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = f"REQ-{uuid.uuid4().hex[:12].upper()}"

        super().save(*args, **kwargs)

    def start(self) -> None:
        if self.status != self.Status.NEW:
            raise ValidationError(
                "В работу можно взять только новую заявку."
            )

        self.status = self.Status.IN_PROGRESS
        self.save(update_fields=["status", "updated_at"])

    def complete(self) -> None:
        if self.status != self.Status.IN_PROGRESS:
            raise ValidationError(
                "Завершить можно только заявку в работе."
            )

        self.status = self.Status.COMPLETED
        self.save(update_fields=["status", "updated_at"])

    def cancel(self) -> None:
        if self.status not in {
            self.Status.NEW,
            self.Status.IN_PROGRESS,
        }:
            raise ValidationError(
                "Отменить можно только открытую заявку."
            )

        self.status = self.Status.CANCELLED
        self.save(update_fields=["status", "updated_at"])

    def change_priority(self, priority: str) -> None:
        if priority not in self.Priority.values:
            raise ValidationError(
                "Неизвестный приоритет."
            )

        self.priority = priority
        self.save(update_fields=["priority", "updated_at"])

    def __str__(self):
        return self.number