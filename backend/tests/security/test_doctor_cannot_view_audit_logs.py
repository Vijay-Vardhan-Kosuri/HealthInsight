"""Security tests ensuring doctors and analysts cannot access audit logs."""
import pytest


@pytest.mark.django_db
def test_non_admin_roles_cannot_view_audit_logs(api_client, doctor_user, analyst_user):
    api_client.force_authenticate(user=doctor_user)
    assert api_client.get("/api/audit-logs/").status_code == 403

    api_client.force_authenticate(user=analyst_user)
    assert api_client.get("/api/audit-logs/").status_code == 403
