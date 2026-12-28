"""Middleware to automatically capture denied API requests in AuditLog."""
from django.utils.deprecation import MiddlewareMixin

from .models import AuditLog
from .services import record_audit_event


class AuditRequestMiddleware(MiddlewareMixin):
    """Logs HTTP 403 Forbidden API responses for security monitoring."""

    def process_response(self, request, response):
        if (
            response.status_code == 403
            and request.path.startswith("/api/")
            and not request.path.startswith("/api/audit-logs/")
        ):
            try:
                record_audit_event(
                    request=request,
                    action="ACCESS_DENIED",
                    resource_type="APIEndpoint",
                    resource_id=request.path[:120],
                    outcome=AuditLog.Outcome.DENIED,
                    details={"status_code": 403},
                )
            except Exception:
                pass
        return response
