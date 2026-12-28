"""Tests for horizontal patient isolation and organization-level isolation."""
from datetime import date

import pytest
from apps.patients.models import Patient


@pytest.mark.django_db
def test_patient_cannot_access_another_patients_record(
    api_client, patient_user, other_patient_user, org_metro, sample_patient
):
    other_p = Patient.objects.create(
        user=other_patient_user,
        organization=org_metro,
        first_name="Other",
        last_name="Patient",
        date_of_birth=date(1992, 1, 1),
        sex="FEMALE",
    )
    api_client.force_authenticate(user=patient_user)
    own_res = api_client.get(f"/api/patients/{sample_patient.id}/")
    assert own_res.status_code == 200

    forbidden_res = api_client.get(f"/api/patients/{other_p.id}/")
    assert forbidden_res.status_code == 404


@pytest.mark.django_db
def test_organization_isolation_prevents_cross_hospital_access(
    api_client, doctor_user, org_city
):
    external_patient = Patient.objects.create(
        organization=org_city,
        first_name="External",
        last_name="Case",
        date_of_birth=date(1980, 3, 10),
        sex="MALE",
    )
    api_client.force_authenticate(user=doctor_user)
    res = api_client.get(f"/api/patients/{external_patient.id}/")
    assert res.status_code == 404
