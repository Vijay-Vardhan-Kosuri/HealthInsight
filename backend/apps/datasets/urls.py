"""URL routing for /api/datasets/."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import UploadedDatasetViewSet

router = DefaultRouter()
router.register(r"", UploadedDatasetViewSet, basename="dataset")

urlpatterns = [
    path("", include(router.urls)),
]
