"""Unit tests for record_audit_event service."""
import pytest
from apps.audit.models import AuditLog
from apps.audit.services import record_audit_event


@pytest.mark.django_db
def test_record_audit_event_captures_user_role_and_org(doctor_user):
    entry = record_audit_event(
        user=doctor_user,
        action="UNIT_TEST_ACTION",
        resource_type="Patient",
        resource_id="123",
        outcome=AuditLog.Outcome.SUCCESS,
    )
    assert entry.user_email == doctor_user.email
    assert "doctor" in entry.user_role
    assert entry.organization == doctor_user.organization
