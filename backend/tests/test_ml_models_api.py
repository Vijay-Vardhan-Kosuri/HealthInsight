"""Tests for ML model training, comparison, and version activation APIs."""
import pytest


@pytest.mark.django_db
def test_analyst_can_train_and_compare_models(api_client, analyst_user):
    api_client.force_authenticate(user=analyst_user)
    res = api_client.post(
        "/api/models/train/",
        {"disease_type": "CARDIOVASCULAR", "algorithm": "logistic_regression", "set_production": True},
        format="json",
    )
    assert res.status_code == 201
    assert res.data["metrics"]["roc_auc"] > 0.5

    cmp_res = api_client.get("/api/models/compare/?disease_type=CARDIOVASCULAR")
    assert cmp_res.status_code == 200
    assert len(cmp_res.data) >= 1
