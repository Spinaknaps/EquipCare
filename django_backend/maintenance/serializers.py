from rest_framework import serializers

from .models import Equipment, MaintenanceRequest


class EquipmentSerializer(serializers.ModelSerializer):
    condition_display = serializers.CharField(
        source="get_condition_display",
        read_only=True,
    )

    needs_repair = serializers.BooleanField(read_only=True)

    class Meta:
        model = Equipment

        fields = (
            "id",
            "inventory_number",
            "name",
            "equipment_type",
            "department",
            "manufacture_year",
            "condition",
            "condition_display",
            "needs_repair",
        )


class MaintenanceRequestSerializer(serializers.ModelSerializer):
    equipment = EquipmentSerializer(read_only=True)

    equipment_id = serializers.PrimaryKeyRelatedField(
        queryset=Equipment.objects.all(),
        source="equipment",
        write_only=True,
    )

    description = serializers.CharField(
        allow_blank=False,
        trim_whitespace=True,
    )

    priority = serializers.ChoiceField(
        choices=MaintenanceRequest.Priority.choices,
    )

    priority_display = serializers.CharField(
        source="get_priority_display",
        read_only=True,
    )

    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    class Meta:
        model = MaintenanceRequest

        fields = (
            "id",
            "number",
            "equipment",
            "equipment_id",
            "description",
            "priority",
            "priority_display",
            "status",
            "status_display",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "number",
            "status",
            "created_at",
            "updated_at",
        )