"""Security tests ensuring search filters are parameterized against SQL injection."""
import pytest


@pytest.mark.django_db
def test_sql_injection_payload_in_patient_search_is_safe(api_client, doctor_user, sample_patient):
    api_client.force_authenticate(user=doctor_user)
    res = api_client.get("/api/patients/?search=' OR '1'='1")
    assert res.status_code == 200
    assert res.data["count"] == 0
