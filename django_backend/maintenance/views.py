from django.core.exceptions import ValidationError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Equipment, MaintenanceRequest
from .serializers import EquipmentSerializer, MaintenanceRequestSerializer


class EquipmentViewSet(viewsets.ModelViewSet):
    queryset = Equipment.objects.all().order_by("id")
    serializer_class = EquipmentSerializer


class MaintenanceRequestViewSet(viewsets.ModelViewSet):
    queryset = MaintenanceRequest.objects.select_related(
        "equipment"
    ).order_by("-created_at")

    serializer_class = MaintenanceRequestSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        request_status = self.request.query_params.get("status")
        priority = self.request.query_params.get("priority")

        if request_status:
            queryset = queryset.filter(status=request_status)

        if priority:
            queryset = queryset.filter(priority=priority)

        return queryset

    def _run_status_method(self, request_obj, method_name):
        try:
            getattr(request_obj, method_name)()
        except ValidationError as exc:
            return Response(
                {"detail": exc.messages[0]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = self.get_serializer(request_obj)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        return self._run_status_method(
            self.get_object(), "start"
        )

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        return self._run_status_method(
            self.get_object(), "complete"
        )

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        return self._run_status_method(
            self.get_object(), "cancel"
        )

    @action(
        detail=True,
        methods=["post"],
        url_path="change-priority",
    )
    def change_priority(self, request, pk=None):
        request_obj = self.get_object()
        priority = request.data.get("priority")

        try:
            request_obj.change_priority(priority)
        except ValidationError as exc:
            return Response(
                {"detail": exc.messages[0]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = self.get_serializer(request_obj)
        return Response(serializer.data)