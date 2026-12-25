from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Equipment:
    inventory_number: str
    name: str
    equipment_type: str
    department: str
    manufacture_year: int
    condition: str

    def needs_repair(self) -> bool:
        return self.condition in {"needs_repair", "in_repair"}

    def change_condition(self, condition: str) -> None:
        self.condition = condition

@dataclass
class MaintenanceRequest:
    number: str
    equipment: Equipment
    description: str
    priority: str
    status: str = field(default="new", init=False)
    created_at: datetime = field(default_factory=datetime.now, init=False)

    def start(self) -> None:
        if self.status != "new":
            raise ValueError("В работу можно взять только новую заявку")
        self.status = "in_progress"

    def complete(self) -> None:
        if self.status != "in_progress":
            raise ValueError("Завершить можно только заявку в работе")
        self.status = "completed"

    def cancel(self) -> None:
        if self.status not in {"new", "in_progress"}:
            raise ValueError("Отменить можно только открытую заявку")
        self.status = "cancelled"

    def change_priority(self, priority: str) -> None:
        if priority not in {"low", "medium", "high", "critical"}:
            raise ValueError("Неизвестный приоритет")
        self.priority = priority