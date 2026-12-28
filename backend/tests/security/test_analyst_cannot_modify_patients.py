"""Security tests ensuring data analysts cannot create or modify patient records."""
import pytest


@pytest.mark.django_db
def test_data_analyst_cannot_create_or_modify_patients(
    api_client, analyst_user, org_metro, sample_patient
):
    api_client.force_authenticate(user=analyst_user)
    res_post = api_client.post(
        "/api/patients/",
        {
            "organization": str(org_metro.id),
            "first_name": "Blocked",
            "last_name": "User",
            "date_of_birth": "1990-01-01",
            "sex": "MALE",
        },
        format="json",
    )
    assert res_post.status_code == 403
    assert api_client.patch(f"/api/patients/{sample_patient.id}/", {"status": "INACTIVE"}, format="json").status_code == 403
