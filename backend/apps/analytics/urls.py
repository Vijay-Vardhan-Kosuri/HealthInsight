"""URL routing for /api/analytics/."""
from django.urls import path

from .views import AnalyticsExportCSVView, DashboardAnalyticsView, PatientPersonalHealthView

urlpatterns = [
    path("dashboard/", DashboardAnalyticsView.as_view(), name="analytics-dashboard"),
    path("export/", AnalyticsExportCSVView.as_view(), name="analytics-export"),
    path("my-health/", PatientPersonalHealthView.as_view(), name="analytics-my-health"),
]
