"""Reusable ViewSet mixins for audit logging and organization scoping."""
from typing import Any

from apps.audit.services import record_audit_event


class AuditLogMixin:
    """Automatically records create, update, and delete audit entries for ModelViewSets."""

    audit_resource_type: str = "Resource"

    def perform_create(self, serializer: Any) -> None:
        instance = serializer.save()
        record_audit_event(
            request=self.request,  # type: ignore[attr-defined]
            action=f"CREATE_{self.audit_resource_type.upper()}",
            resource_type=self.audit_resource_type,
            resource_id=str(getattr(instance, "pk", "")),
            outcome="SUCCESS",
            details={"method": "POST"},
        )

    def perform_update(self, serializer: Any) -> None:
        instance = serializer.save()
        record_audit_event(
            request=self.request,  # type: ignore[attr-defined]
            action=f"UPDATE_{self.audit_resource_type.upper()}",
            resource_type=self.audit_resource_type,
            resource_id=str(getattr(instance, "pk", "")),
            outcome="SUCCESS",
            details={"method": self.request.method},  # type: ignore[attr-defined]
        )

    def perform_destroy(self, instance: Any) -> None:
        pk = str(getattr(instance, "pk", ""))
        super().perform_destroy(instance)  # type: ignore[misc]
        record_audit_event(
            request=self.request,  # type: ignore[attr-defined]
            action=f"DELETE_{self.audit_resource_type.upper()}",
            resource_type=self.audit_resource_type,
            resource_id=pk,
            outcome="SUCCESS",
            details={"method": "DELETE"},
        )
