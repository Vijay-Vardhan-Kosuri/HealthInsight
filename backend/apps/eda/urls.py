"""URL routing for /api/eda/."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AnalysisJobViewSet, DatasetCompareView

router = DefaultRouter()
router.register(r"jobs", AnalysisJobViewSet, basename="eda-job")

urlpatterns = [
    path("compare-datasets/", DatasetCompareView.as_view(), name="eda-compare-datasets"),
    path("", include(router.urls)),
]
