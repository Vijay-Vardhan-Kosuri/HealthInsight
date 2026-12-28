"""URL routing for organizations and departments."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DepartmentViewSet, OrganizationViewSet

router = DefaultRouter()
router.register(r"departments", DepartmentViewSet, basename="department")
router.register(r"", OrganizationViewSet, basename="organization")

urlpatterns = [
    path("", include(router.urls)),
]
