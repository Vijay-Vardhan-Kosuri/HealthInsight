"""URL routing for /api/risk-monitoring/."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import RiskMonitoringViewSet, RiskThresholdViewSet

router = DefaultRouter()
router.register(r"thresholds", RiskThresholdViewSet, basename="risk-threshold")
router.register(r"", RiskMonitoringViewSet, basename="risk-monitoring")

urlpatterns = [
    path("", include(router.urls)),
]
