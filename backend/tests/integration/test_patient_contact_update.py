"""Integration tests for Patient self-service contact updates."""
import pytest


@pytest.mark.django_db
def test_patient_can_update_own_contact_but_not_clinical_fields(
    api_client, patient_user, sample_patient
):
    api_client.force_authenticate(user=patient_user)
    c_res = api_client.patch(
        f"/api/patients/{sample_patient.id}/update-contact/",
        {"phone": "+91-9876500000", "city": "Pune"},
        format="json",
    )
    assert c_res.status_code == 200
    assert c_res.data["city"] == "Pune"

    # Cannot directly patch clinical fields
    p_res = api_client.patch(
        f"/api/patients/{sample_patient.id}/",
        {"status": "DISCHARGED"},
        format="json",
    )
    assert p_res.status_code == 403
