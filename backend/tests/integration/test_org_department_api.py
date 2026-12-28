"""Integration tests for Organizations and Departments APIs."""
import pytest


@pytest.mark.django_db
def test_super_admin_creates_org_and_hospital_admin_creates_department(
    api_client, super_admin_user, hospital_admin_user, org_metro
):
    api_client.force_authenticate(user=super_admin_user)
    org_res = api_client.post(
        "/api/organizations/",
        {"name": "Apollo Research", "code": "APOLLO-1", "organization_type": "HOSPITAL"},
        format="json",
    )
    assert org_res.status_code == 201

    api_client.force_authenticate(user=hospital_admin_user)
    # Hospital admin cannot create new org
    assert (
        api_client.post(
            "/api/organizations/",
            {"name": "Unauthorized Org", "code": "UNAUTH"},
            format="json",
        ).status_code
        == 403
    )
    # Hospital admin can create department in their own org
    dept_res = api_client.post(
        "/api/organizations/departments/",
        {"organization": str(org_metro.id), "name": "Oncology", "code": "ONCO"},
        format="json",
    )
    assert dept_res.status_code == 201
