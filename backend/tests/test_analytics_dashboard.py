"""Tests for Healthcare Analytics dashboard KPIs, filters, and CSV export."""
import pytest


@pytest.mark.django_db
def test_analytics_dashboard_computes_real_patient_kpis(
    api_client, analyst_user, sample_patient
):
    api_client.force_authenticate(user=analyst_user)
    res = api_client.get("/api/analytics/dashboard/")
    assert res.status_code == 200
    assert res.data["kpis"]["total_patients"] == 1
    assert res.data["kpis"]["average_bmi"] == sample_patient.bmi

    export_res = api_client.get("/api/analytics/export/")
    assert export_res.status_code == 200
    assert "text/csv" in export_res["Content-Type"]
