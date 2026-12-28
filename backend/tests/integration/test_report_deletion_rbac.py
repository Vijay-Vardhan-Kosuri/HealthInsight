"""Integration test for Report deletion RBAC."""
import pytest


@pytest.mark.django_db
def test_doctor_cannot_delete_report_but_admin_can(
    api_client, doctor_user, hospital_admin_user
):
    api_client.force_authenticate(user=doctor_user)
    rep = api_client.post(
        "/api/reports/generate/",
        {"report_type": "HEALTHCARE_ANALYTICS", "export_format": "CSV"},
        format="json",
    ).data
    assert api_client.delete(f"/api/reports/{rep['id']}/").status_code == 403

    api_client.force_authenticate(user=hospital_admin_user)
    assert api_client.delete(f"/api/reports/{rep['id']}/").status_code == 204
