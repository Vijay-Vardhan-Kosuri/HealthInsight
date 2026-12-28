"""Integration tests for User Management API (create, activate, deactivate, assign-roles)."""
import pytest


@pytest.mark.django_db
def test_admin_user_lifecycle_management(api_client, hospital_admin_user, org_metro):
    api_client.force_authenticate(user=hospital_admin_user)
    create_res = api_client.post(
        "/api/users/",
        {
            "email": "newdoc@test.local",
            "first_name": "Riya",
            "last_name": "Kapoor",
            "password": "DocPassword@2026",
            "role_codes": ["doctor"],
        },
        format="json",
    )
    assert create_res.status_code == 201
    uid = create_res.data["id"]

    deact_res = api_client.post(f"/api/users/{uid}/deactivate/")
    assert deact_res.status_code == 200
    assert deact_res.data["is_active"] is False

    act_res = api_client.post(f"/api/users/{uid}/activate/")
    assert act_res.status_code == 200
    assert act_res.data["is_active"] is True
