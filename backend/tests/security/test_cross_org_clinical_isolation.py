"""Security tests for cross-organization clinical record isolation."""
from datetime import date

import pytest
from apps.clinical_records.models import ClinicalObservation
from apps.patients.models import Patient


@pytest.mark.django_db
def test_doctor_cannot_view_observations_from_other_organization(
    api_client, doctor_user, org_city
):
    ext_patient = Patient.objects.create(
        organization=org_city,
        first_name="City",
        last_name="Patient",
        date_of_birth=date(1982, 5, 5),
        sex="FEMALE",
    )
    obs = ClinicalObservation.objects.create(patient=ext_patient, systolic_bp=130, diastolic_bp=80)
    api_client.force_authenticate(user=doctor_user)
    res = api_client.get(f"/api/clinical-observations/{obs.id}/")
    assert res.status_code == 404
