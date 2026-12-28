"""Tests for system administration overview and settings RBAC."""
import pytest


@pytest.mark.django_db
def test_super_admin_can_manage_settings_and_view_overview(api_client, super_admin_user, doctor_user):
    api_client.force_authenticate(user=doctor_user)
    assert api_client.get("/api/settings/").status_code == 403

    api_client.force_authenticate(user=super_admin_user)
    ov_res = api_client.get("/api/settings/system-overview/")
    assert ov_res.status_code == 200
    assert ov_res.data["database_status"] == "CONNECTED"

    set_res = api_client.post(
        "/api/settings/",
        {"key": "retention_days", "value": {"days": 2555}, "category": "COMPLIANCE"},
        format="json",
    )
    assert set_res.status_code == 201
