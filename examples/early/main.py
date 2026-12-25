from pathlib import Path

from examples.early.equipment_io import load_equipment
from examples.early.models import Equipment, MaintenanceRequest
from examples.early.service import MaintenanceService


ROOT = Path(__file__).resolve().parent


def create_demo_requests(equipment: list[Equipment]) -> MaintenanceService:
    compressor, lathe = equipment
    service = MaintenanceService()

    service.add(MaintenanceRequest(
        number="REQ-001",
        equipment=compressor,
        description="Компрессор теряет давление",
        priority="high",
    ))
    service.add(MaintenanceRequest(
        number="REQ-002",
        equipment=lathe,
        description="Станок перегревается",
        priority="critical",
    ))
    service.add(MaintenanceRequest(
        number="REQ-003",
        equipment=compressor,
        description="Плановый осмотр",
        priority="low",
    ))

    return service

def main() -> None:
    equipment = load_equipment(ROOT / "data" / "equipment.json")
    service = create_demo_requests(equipment)

    open_urgent_requests = []
    for status in ("new", "in_progress"):
        for priority in ("high", "critical"):
            matching = service.filter_requests(status=status, priority=priority)
            open_urgent_requests.extend(matching)

    lines = [
        "Отчёт по обслуживанию оборудования",
        f"Всего заявок: {len(service.get_all())}",
        f"Открытых заявок высокого и критического приоритета: {len(open_urgent_requests)}",
        "",
    ]

    for request in open_urgent_requests:
        lines.append(
            f"{request.number} | {request.equipment.name} | "
            f"{request.priority} | {request.status} | {request.description}"
        )

    report = "\n".join(lines)
    print(report)
    (ROOT / "report.txt").write_text(report + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()