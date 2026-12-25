from django.contrib import admin

from .models import Equipment, MaintenanceRequest


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = (
        "inventory_number",
        "name",
        "equipment_type",
        "department",
        "condition",
    )
    list_filter = ("condition", "department")
    search_fields = ("inventory_number", "name")


@admin.register(MaintenanceRequest)
class MaintenanceRequestAdmin(admin.ModelAdmin):
    list_display = (
        "number",
        "equipment",
        "priority",
        "status",
        "created_at",
    )
    list_filter = ("priority", "status")
    search_fields = ("number", "equipment__inventory_number")