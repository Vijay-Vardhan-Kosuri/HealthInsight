"""Integration test verifying AuditRequestMiddleware records 403 denied responses."""
import pytest
from apps.audit.models import AuditLog


@pytest.mark.django_db
def test_middleware_records_denied_api_access(api_client, patient_user):
    api_client.force_authenticate(user=patient_user)
    res = api_client.get("/api/settings/")
    assert res.status_code == 403
    assert AuditLog.objects.filter(
        user=patient_user, action="ACCESS_DENIED", outcome=AuditLog.Outcome.DENIED
    ).exists()
