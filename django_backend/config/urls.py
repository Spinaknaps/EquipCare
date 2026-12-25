from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from maintenance.views import EquipmentViewSet, MaintenanceRequestViewSet


router = DefaultRouter()
router.register("equipment", EquipmentViewSet)
router.register("requests", MaintenanceRequestViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
]