from examples.early.models import MaintenanceRequest


class MaintenanceService:
    def __init__(self) -> None:
        self._requests: dict[str, MaintenanceRequest] = {}

    def add(self, request: MaintenanceRequest) -> None:
        if request.number in self._requests:
            raise ValueError(f"Заявка {request.number} уже существует")
        self._requests[request.number] = request

    def get_by_id(self, request_id: str) -> MaintenanceRequest | None:
        return self._requests.get(request_id)

    def get_all(self) -> list[MaintenanceRequest]:
        return list(self._requests.values())
    
    def filter_requests(
        self,
        *,
        status: str | None = None,
        priority: str | None = None,
    ) -> list[MaintenanceRequest]:
        result = []

        for request in self._requests.values():
            if status is not None and request.status != status:
                continue
            if priority is not None and request.priority != priority:
                continue
            result.append(request)

        return result
    