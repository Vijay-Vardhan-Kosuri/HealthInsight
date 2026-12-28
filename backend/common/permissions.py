"""RBAC permission classes and object-level isolation helpers for HealthInsight."""
from typing import Any

from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

ROLE_SUPER_ADMIN = "super_admin"
ROLE_HOSPITAL_ADMIN = "hospital_admin"
ROLE_DOCTOR = "doctor"
ROLE_DATA_ANALYST = "data_analyst"
ROLE_PATIENT = "patient"

ALL_ROLES = (
    ROLE_SUPER_ADMIN,
    ROLE_HOSPITAL_ADMIN,
    ROLE_DOCTOR,
    ROLE_DATA_ANALYST,
    ROLE_PATIENT,
)


def user_has_role(user: Any, *role_codes: str) -> bool:
    """Return True if the authenticated user holds any of the specified role codes."""
    if not user or not user.is_authenticated:
        return False
    if getattr(user, "is_superuser", False):
        return True
    return user.user_roles.filter(role__code__in=role_codes, role__is_active=True).exists()


def user_has_permission(user: Any, perm_code: str) -> bool:
    """Return True if the user's active roles grant the specified permission code."""
    if not user or not user.is_authenticated:
        return False
    if getattr(user, "is_superuser", False) or user_has_role(user, ROLE_SUPER_ADMIN):
        return True
    return user.user_roles.filter(
        role__is_active=True,
        role__role_permissions__permission__code=perm_code,
    ).exists()


class HasRole(BasePermission):
    """Allow access only to users holding at least one of view.allowed_roles."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False
        allowed_roles = getattr(view, "allowed_roles", None)
        if not allowed_roles:
            return True
        return user_has_role(request.user, *allowed_roles)


class HasRBACPermission(BasePermission):
    """Allow access only when the user holds the required RBAC permission code(s)."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False
        perm_map = getattr(view, "rbac_permissions", None)
        if isinstance(perm_map, dict):
            method = (request.method or "GET").lower()
            action = getattr(view, "action", None) or method
            required = perm_map.get(action) or perm_map.get(method)
            if not required:
                return True
            if isinstance(required, str):
                return user_has_permission(request.user, required)
            return any(user_has_permission(request.user, code) for code in required)

        required_perm = getattr(view, "required_permission", None)
        if not required_perm:
            return True
        return user_has_permission(request.user, required_perm)


class IsSuperAdmin(BasePermission):
    """Restrict access strictly to Super Admin users."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return user_has_role(request.user, ROLE_SUPER_ADMIN)


class IsHospitalAdminOrSuperAdmin(BasePermission):
    """Restrict access to Super Admin or Hospital Administrator."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN)


class IsClinicalStaff(BasePermission):
    """Allow Super Admin, Hospital Admin, or Doctor / Healthcare Professional."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return user_has_role(
            request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN, ROLE_DOCTOR
        )


class IsAnalyticsAuthorized(BasePermission):
    """Allow Super Admin, Hospital Admin, Doctor, or Data Analyst."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return user_has_role(
            request.user,
            ROLE_SUPER_ADMIN,
            ROLE_HOSPITAL_ADMIN,
            ROLE_DOCTOR,
            ROLE_DATA_ANALYST,
        )


class OrganizationIsolationMixin:
    """Mixin for ViewSets to enforce organization-level and patient-level isolation."""

    organization_field = "organization"
    patient_user_field = "user"

    def filter_queryset_by_scope(self, queryset: Any) -> Any:
        user = self.request.user  # type: ignore[attr-defined]
        if not user or not user.is_authenticated:
            return queryset.none()

        if user.is_superuser or user_has_role(user, ROLE_SUPER_ADMIN):
            return queryset

        if user_has_role(user, ROLE_PATIENT):
            if hasattr(queryset.model, "user_id"):
                return queryset.filter(user=user)
            if hasattr(queryset.model, "patient_id"):
                return queryset.filter(patient__user=user)
            return queryset.none()

        if user.organization_id:
            if hasattr(queryset.model, f"{self.organization_field}_id"):
                return queryset.filter(**{f"{self.organization_field}_id": user.organization_id})
            if hasattr(queryset.model, "patient_id"):
                return queryset.filter(patient__organization_id=user.organization_id)
        return queryset.none()
