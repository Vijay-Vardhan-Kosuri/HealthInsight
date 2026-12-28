"""Read-only views for audit log inspection and CSV export."""
import csv

from common.pagination import LargeResultsSetPagination
from common.permissions import (
    ROLE_HOSPITAL_ADMIN,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from django.http import HttpResponse
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only access to immutable audit logs for Super Admin and Hospital Admin."""

    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = LargeResultsSetPagination
    filterset_fields = ["action", "resource_type", "outcome", "user_email"]
    search_fields = ["user_email", "action", "resource_type", "resource_id", "request_path"]
    ordering_fields = ["timestamp", "action", "outcome"]

    def check_permissions(self, request):
        super().check_permissions(request)
        if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN):
            self.permission_denied(
                request, message="You do not have permission to view audit logs."
            )

    def get_queryset(self):
        user = self.request.user
        qs = AuditLog.objects.select_related("organization", "user").all()
        if user_has_role(user, ROLE_SUPER_ADMIN):
            return qs
        if user.organization_id:
            return qs.filter(organization_id=user.organization_id)
        return qs.none()

    @action(detail=False, methods=["get"])
    def export(self, request):
        """Export filtered audit logs as CSV."""
        queryset = self.filter_queryset(self.get_queryset())[:5000]
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="audit_logs.csv"'
        writer = csv.writer(response)
        writer.writerow(
            [
                "Timestamp",
                "User Email",
                "Role",
                "Action",
                "Resource Type",
                "Resource ID",
                "Outcome",
                "IP Address",
                "Method",
                "Path",
            ]
        )
        for log in queryset:
            writer.writerow(
                [
                    log.timestamp.isoformat(),
                    log.user_email,
                    log.user_role,
                    log.action,
                    log.resource_type,
                    log.resource_id,
                    log.outcome,
                    log.ip_address or "",
                    log.request_method,
                    log.request_path,
                ]
            )
        return response
