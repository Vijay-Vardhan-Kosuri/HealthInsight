"""Audit logging service for recording security and clinical access events."""
from typing import Any

from common.utils import get_client_ip, get_user_agent
from django.http import HttpRequest

from .models import AuditLog


def record_audit_event(
    *,
    action: str,
    resource_type: str,
    resource_id: str = "",
    outcome: str = AuditLog.Outcome.SUCCESS,
    request: HttpRequest | None = None,
    user: Any = None,
    user_email: str = "",
    organization: Any = None,
    details: dict[str, Any] | None = None,
) -> AuditLog:
    """Create an immutable AuditLog entry safely without interrupting caller flow."""
    resolved_user = user
    if resolved_user is None and request is not None:
        req_user = getattr(request, "user", None)
        if req_user is not None and getattr(req_user, "is_authenticated", False):
            resolved_user = req_user

    resolved_email = user_email
    resolved_role = ""
    resolved_org = organization

    if resolved_user is not None and getattr(resolved_user, "is_authenticated", False):
        resolved_email = resolved_email or getattr(resolved_user, "email", "")
        if resolved_org is None:
            resolved_org = getattr(resolved_user, "organization", None)
        try:
            roles = list(resolved_user.user_roles.values_list("role__code", flat=True))
            resolved_role = ",".join(roles)
        except Exception:
            resolved_role = ""

    ip_address = get_client_ip(request) if request is not None else None
    user_agent = get_user_agent(request) if request is not None else ""
    method = getattr(request, "method", "") if request is not None else ""
    path = getattr(request, "path", "")[:500] if request is not None else ""

    return AuditLog.objects.create(
        user=resolved_user if (resolved_user and getattr(resolved_user, "pk", None)) else None,
        user_email=resolved_email,
        user_role=resolved_role,
        organization=resolved_org,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id or ""),
        outcome=outcome,
        ip_address=ip_address,
        user_agent=user_agent,
        request_method=method,
        request_path=path,
        details=details or {},
    )
