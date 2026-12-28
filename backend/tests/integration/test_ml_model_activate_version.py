"""Integration test for activating a trained ML model version."""
import pytest


@pytest.mark.django_db
def test_activate_model_version_switches_production_flag(api_client, analyst_user):
    api_client.force_authenticate(user=analyst_user)
    v1 = api_client.post(
        "/api/models/train/",
        {"disease_type": "CKD", "algorithm": "logistic_regression", "set_production": True},
        format="json",
    ).data
    v2 = api_client.post(
        "/api/models/train/",
        {"disease_type": "CKD", "algorithm": "decision_tree", "set_production": True},
        format="json",
    ).data
    assert v2["is_production"] is True

    act_res = api_client.post(
        "/api/models/activate-version/", {"version_id": v1["id"]}, format="json"
    )
    assert act_res.status_code == 200
    assert act_res.data["is_production"] is True
