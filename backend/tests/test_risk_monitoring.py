"""Tests for risk monitoring segmentation and clinician review."""
import pytest
from apps.risk_monitoring.models import RiskMonitoringRecord


@pytest.mark.django_db
def test_risk_monitoring_summary_and_mark_reviewed(api_client, doctor_user, sample_patient):
    rec = RiskMonitoringRecord.objects.create(
        patient=sample_patient,
        disease_type="HYPERTENSION",
        risk_level="HIGH",
        risk_score=0.68,
        requires_review=True,
    )
    api_client.force_authenticate(user=doctor_user)
    sum_res = api_client.get("/api/risk-monitoring/summary/")
    assert sum_res.status_code == 200
    assert sum_res.data["pending_reviews"] == 1

    rev_res = api_client.post(f"/api/risk-monitoring/{rec.id}/mark-reviewed/")
    assert rev_res.status_code == 200
    assert rev_res.data["requires_review"] is False
