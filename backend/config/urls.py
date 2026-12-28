"""Root URL configuration for HealthInsight API and OpenAPI documentation."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    # OpenAPI / Swagger Documentation
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    # Domain API Modules
    path("api/auth/", include("apps.accounts.urls")),
    path("api/users/", include("apps.accounts.user_urls")),
    path("api/roles/", include("apps.rbac.urls")),
    path("api/permissions/", include("apps.rbac.permission_urls")),
    path("api/organizations/", include("apps.organizations.urls")),
    path("api/patients/", include("apps.patients.urls")),
    path("api/medical-history/", include("apps.clinical_records.urls")),
    path("api/clinical-observations/", include("apps.clinical_records.observation_urls")),
    path("api/analytics/", include("apps.analytics.urls")),
    path("api/datasets/", include("apps.datasets.urls")),
    path("api/eda/", include("apps.eda.urls")),
    path("api/predictions/", include("apps.predictions.urls")),
    path("api/models/", include("apps.ml_models.urls")),
    path("api/risk-monitoring/", include("apps.risk_monitoring.urls")),
    path("api/reports/", include("apps.reports.urls")),
    path("api/notifications/", include("apps.notifications.urls")),
    path("api/audit-logs/", include("apps.audit.urls")),
    path("api/settings/", include("apps.administration.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
