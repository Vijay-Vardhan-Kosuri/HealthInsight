"""URL routing for /api/models/."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import MLModelViewSet

router = DefaultRouter()
router.register(r"", MLModelViewSet, basename="ml-model")

urlpatterns = [
    path("", include(router.urls)),
]
