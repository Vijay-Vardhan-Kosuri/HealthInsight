"""Tests for immutable AuditLog enforcement and CSV export."""
import pytest
from apps.audit.models import AuditLog
from django.core.exceptions import PermissionDenied


@pytest.mark.django_db
def test_audit_log_cannot_be_modified_or_deleted(super_admin_user, api_client):
    log = AuditLog.objects.create(
        user=super_admin_user,
        user_email=super_admin_user.email,
        action="TEST_EVENT",
        resource_type="System",
    )
    with pytest.raises(PermissionDenied):
        log.action = "TAMPERED"
        log.save()

    with pytest.raises(PermissionDenied):
        log.delete()

    api_client.force_authenticate(user=super_admin_user)
    assert api_client.get("/api/audit-logs/").status_code == 200
    assert api_client.get("/api/audit-logs/export/").status_code == 200
