"""Views for organizations and departments with RBAC and org isolation."""
from common.mixins import AuditLogMixin
from common.permissions import (
    ROLE_HOSPITAL_ADMIN,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Department, Organization
from .serializers import DepartmentSerializer, OrganizationSerializer


class OrganizationViewSet(AuditLogMixin, viewsets.ModelViewSet):
    """Manage healthcare organizations. Super Admin sees all; others see their own."""

    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated]
    audit_resource_type = "Organization"
    search_fields = ["name", "code", "city", "state"]
    filterset_fields = ["organization_type", "is_active"]

    def get_queryset(self):
        user = self.request.user
        if user_has_role(user, ROLE_SUPER_ADMIN):
            return Organization.objects.all()
        if user.organization_id:
            return Organization.objects.filter(id=user.organization_id)
        return Organization.objects.none()

    def check_permissions(self, request):
        super().check_permissions(request)
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN):
                self.permission_denied(
                    request, message="Only administrators can modify organizations."
                )
            if request.method == "POST" and not user_has_role(request.user, ROLE_SUPER_ADMIN):
                self.permission_denied(
                    request, message="Only Super Admins can create new organizations."
                )


class DepartmentViewSet(AuditLogMixin, viewsets.ModelViewSet):
    """Manage departments scoped by organization."""

    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated]
    audit_resource_type = "Department"
    search_fields = ["name", "code", "head_name"]
    filterset_fields = ["organization", "is_active"]

    def get_queryset(self):
        user = self.request.user
        if user_has_role(user, ROLE_SUPER_ADMIN):
            return Department.objects.select_related("organization").all()
        if user.organization_id:
            return Department.objects.select_related("organization").filter(
                organization_id=user.organization_id
            )
        return Department.objects.none()

    def check_permissions(self, request):
        super().check_permissions(request)
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN):
                self.permission_denied(
                    request, message="Only administrators can manage departments."
                )
