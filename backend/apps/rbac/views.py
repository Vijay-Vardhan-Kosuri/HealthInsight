"""Views for managing RBAC roles and permissions."""
from common.permissions import (
    ROLE_HOSPITAL_ADMIN,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import record_audit_event

from .models import Permission, Role, RolePermission
from .serializers import PermissionSerializer, RoleSerializer


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    """List available RBAC permissions."""

    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["code", "name", "module"]
    filterset_fields = ["module"]

    def check_permissions(self, request):
        super().check_permissions(request)
        if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN):
            self.permission_denied(request, message="Only administrators can view permissions.")


class RoleViewSet(viewsets.ModelViewSet):
    """Manage roles and role-permission assignments."""

    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["code", "name"]
    filterset_fields = ["is_active", "is_system_role"]

    def check_permissions(self, request):
        super().check_permissions(request)
        if request.method in ("GET", "HEAD", "OPTIONS"):
            if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN):
                self.permission_denied(request, message="Only administrators can view roles.")
        else:
            if not user_has_role(request.user, ROLE_SUPER_ADMIN):
                self.permission_denied(
                    request, message="Only Super Admins can create or modify roles and permissions."
                )

    def perform_destroy(self, instance: Role) -> None:
        if instance.is_system_role:
            from rest_framework.exceptions import ValidationError

            raise ValidationError("System roles cannot be deleted.")
        role_id = str(instance.id)
        role_code = instance.code
        super().perform_destroy(instance)
        record_audit_event(
            request=self.request,
            action="DELETE_ROLE",
            resource_type="Role",
            resource_id=role_id,
            details={"code": role_code},
        )

    @action(detail=True, methods=["put", "post"], url_path="permissions")
    def update_permissions(self, request, pk=None):
        """Replace the permission set for a specific role and record an audit trail."""
        role = self.get_object()
        codes = request.data.get("permission_codes", [])
        if not isinstance(codes, list):
            return Response(
                {"error": {"code": "invalid_payload", "message": "permission_codes must be a list."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        perms = Permission.objects.filter(code__in=codes)
        RolePermission.objects.filter(role=role).delete()
        RolePermission.objects.bulk_create(
            [RolePermission(role=role, permission=p, granted_by=request.user) for p in perms]
        )
        record_audit_event(
            request=request,
            action="UPDATE_ROLE_PERMISSIONS",
            resource_type="Role",
            resource_id=str(role.id),
            details={"role_code": role.code, "permission_codes": list(perms.values_list("code", flat=True))},
        )
        return Response(RoleSerializer(role, context={"request": request}).data)
