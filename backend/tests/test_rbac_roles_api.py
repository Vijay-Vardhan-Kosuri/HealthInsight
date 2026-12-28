"""Tests for RBAC roles and permissions management APIs."""
import pytest
from apps.rbac.models import Role


@pytest.mark.django_db
def test_super_admin_can_create_custom_role_and_update_permissions(api_client, super_admin_user):
    api_client.force_authenticate(user=super_admin_user)
    create_res = api_client.post(
        "/api/roles/",
        {
            "code": "clinical_auditor",
            "name": "Clinical Auditor",
            "description": "Reviews audit logs and reports.",
            "permission_codes": ["audit.view", "reports.view"],
        },
        format="json",
    )
    assert create_res.status_code == 201
    role_id = create_res.data["id"]

    upd_res = api_client.put(
        f"/api/roles/{role_id}/permissions/",
        {"permission_codes": ["audit.view", "reports.view", "analytics.view"]},
        format="json",
    )
    assert upd_res.status_code == 200
    assert len(upd_res.data["permissions"]) == 3


@pytest.mark.django_db
def test_system_role_cannot_be_deleted(api_client, super_admin_user):
    api_client.force_authenticate(user=super_admin_user)
    role = Role.objects.get(code="doctor")
    res = api_client.delete(f"/api/roles/{role.id}/")
    assert res.status_code == 400
