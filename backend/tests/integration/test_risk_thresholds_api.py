"""Integration tests for RiskThresholdConfig API."""
import pytest


@pytest.mark.django_db
def test_doctor_can_configure_risk_thresholds(api_client, doctor_user):
    api_client.force_authenticate(user=doctor_user)
    res = api_client.post(
        "/api/risk-monitoring/thresholds/",
        {
            "disease_type": "DIABETES",
            "moderate_threshold": 0.30,
            "high_threshold": 0.55,
            "critical_threshold": 0.80,
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["high_threshold"] == 0.55
