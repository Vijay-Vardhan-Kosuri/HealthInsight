"""Integration tests for analytics department and date-range filtering."""
import pytest


@pytest.mark.django_db
def test_analytics_department_filter_returns_accurate_counts(
    api_client, analyst_user, sample_patient, dept_cardio
):
    api_client.force_authenticate(user=analyst_user)
    res_match = api_client.get(f"/api/analytics/dashboard/?department={dept_cardio.id}")
    assert res_match.status_code == 200
    assert res_match.data["kpis"]["total_patients"] == 1

    res_empty = api_client.get("/api/analytics/dashboard/?start_date=2099-01-01")
    assert res_empty.status_code == 200
    assert res_empty.data["kpis"]["total_patients"] == 0
