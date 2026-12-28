"""URL routing for /api/clinical-observations/."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ClinicalObservationViewSet

router = DefaultRouter()
router.register(r"", ClinicalObservationViewSet, basename="clinical-observation")

urlpatterns = [
    path("", include(router.urls)),
]
