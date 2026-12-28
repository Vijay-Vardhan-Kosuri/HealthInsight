"""Integration tests for patient personal health portal endpoint."""
import pytest


@pytest.mark.django_db
def test_patient_personal_health_endpoint_returns_own_indicators(
    api_client, patient_user, sample_patient
):
    api_client.force_authenticate(user=patient_user)
    res = api_client.get("/api/analytics/my-health/")
    assert res.status_code == 200
    assert res.data["patient"]["patient_code"] == sample_patient.patient_code
