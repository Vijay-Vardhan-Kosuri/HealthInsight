"""Security tests verifying JSON API responses do not execute or reflect raw HTML."""
import pytest


@pytest.mark.django_db
def test_api_returns_application_json_content_type(api_client, doctor_user, org_metro):
    api_client.force_authenticate(user=doctor_user)
    res = api_client.post(
        "/api/patients/",
        {
            "organization": str(org_metro.id),
            "first_name": "<script>alert(1)</script>",
            "last_name": "Tester",
            "date_of_birth": "1990-01-01",
            "sex": "MALE",
        },
        format="json",
    )
    assert res.status_code == 201
    assert "application/json" in res["Content-Type"]
