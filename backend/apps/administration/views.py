"""Views for application settings and system administration overview."""
from common.permissions import (
    ROLE_HOSPITAL_ADMIN,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from django.db import connection
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.audit.services import record_audit_event
from apps.datasets.models import UploadedDataset
from apps.ml_models.models import ModelVersion
from apps.patients.models import Patient
from apps.reports.models import Report

from .models import ApplicationSetting
from .serializers import ApplicationSettingSerializer


class ApplicationSettingViewSet(viewsets.ModelViewSet):
    """Manage application settings and view system health overview."""

    serializer_class = ApplicationSettingSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["category"]
    search_fields = ["key", "description"]

    def check_permissions(self, request):
        super().check_permissions(request)
        if request.method in ("GET", "HEAD", "OPTIONS"):
            if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN):
                self.permission_denied(request, message="Not authorized to view settings.")
        elif not user_has_role(request.user, ROLE_SUPER_ADMIN):
            self.permission_denied(
                request, message="Only Super Admins can modify application settings."
            )

    def get_queryset(self):
        qs = ApplicationSetting.objects.all()
        if user_has_role(self.request.user, ROLE_SUPER_ADMIN):
            return qs
        return qs.filter(is_sensitive=False)

    def perform_create(self, serializer):
        obj = serializer.save(updated_by=self.request.user)
        record_audit_event(
            request=self.request,
            action="CREATE_SETTING",
            resource_type="ApplicationSetting",
            resource_id=str(obj.id),
            details={"key": obj.key},
        )

    def perform_update(self, serializer):
        obj = serializer.save(updated_by=self.request.user)
        record_audit_event(
            request=self.request,
            action="UPDATE_SETTING",
            resource_type="ApplicationSetting",
            resource_id=str(obj.id),
            details={"key": obj.key},
        )

    @action(detail=False, methods=["get"], url_path="system-overview")
    def system_overview(self, request):
        """Return database status, user stats, ML registry stats, and audit counts."""
        db_ok = True
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception:
            db_ok = False

        return Response(
            {
                "database_status": "CONNECTED" if db_ok else "ERROR",
                "database_engine": connection.vendor,
                "users": {
                    "total": User.objects.count(),
                    "active": User.objects.filter(is_active=True).count(),
                    "mfa_enabled": User.objects.filter(mfa_enabled=True).count(),
                },
                "patients_total": Patient.objects.count(),
                "datasets_total": UploadedDataset.objects.count(),
                "ml_versions_total": ModelVersion.objects.count(),
                "production_models": ModelVersion.objects.filter(is_production=True).count(),
                "reports_total": Report.objects.count(),
                "audit_logs_total": AuditLog.objects.count(),
            }
        )
