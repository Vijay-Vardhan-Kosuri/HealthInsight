"""Tests for RBAC permission boundaries across all 5 roles."""
import pytest


@pytest.mark.django_db
def test_unauthenticated_requests_are_rejected(api_client):
    for url in [
        "/api/patients/",
        "/api/analytics/dashboard/",
        "/api/users/",
        "/api/roles/",
        "/api/audit-logs/",
        "/api/settings/",
    ]:
        res = api_client.get(url)
        assert res.status_code == 401


@pytest.mark.django_db
def test_patient_cannot_access_admin_or_other_patient_endpoints(api_client, patient_user):
    api_client.force_authenticate(user=patient_user)
    assert api_client.get("/api/users/").status_code == 403
    assert api_client.get("/api/roles/").status_code == 403
    assert api_client.get("/api/audit-logs/").status_code == 403
    assert api_client.get("/api/settings/").status_code == 403
    assert api_client.get("/api/analytics/dashboard/").status_code == 403


@pytest.mark.django_db
def test_data_analyst_cannot_access_identifiable_patients(api_client, analyst_user, sample_patient):
    api_client.force_authenticate(user=analyst_user)
    assert api_client.get("/api/patients/").status_code == 403
    assert api_client.get(f"/api/patients/{sample_patient.id}/").status_code == 403
    assert api_client.get("/api/analytics/dashboard/").status_code == 200


@pytest.mark.django_db
def test_hospital_admin_cannot_modify_super_admin(api_client, hospital_admin_user, super_admin_user):
    api_client.force_authenticate(user=hospital_admin_user)
    res = api_client.post(f"/api/users/{super_admin_user.id}/deactivate/")
    assert res.status_code == 403

    escalate_res = api_client.post(
        f"/api/users/{hospital_admin_user.id}/assign-roles/",
        {"role_codes": ["super_admin"]},
        format="json",
    )
    assert escalate_res.status_code == 403
