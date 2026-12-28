"""Security tests ensuring patients cannot train or activate ML models."""
import pytest


@pytest.mark.django_db
def test_patient_cannot_train_or_activate_ml_models(api_client, patient_user):
    api_client.force_authenticate(user=patient_user)
    assert api_client.post("/api/models/train/", {"disease_type": "DIABETES"}, format="json").status_code == 403
    assert api_client.post("/api/models/activate-version/", {"version_id": "00000000-0000-0000-0000-000000000000"}, format="json").status_code == 403
