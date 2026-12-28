"""Security tests for cross-organization report isolation."""
import pytest
from apps.reports.models import Report


@pytest.mark.django_db
def test_user_cannot_access_reports_from_other_organization(
    api_client, hospital_admin_user, org_city
):
    ext_report = Report.objects.create(
        organization=org_city,
        title="External Org Report",
        report_type=Report.ReportType.HEALTHCARE_ANALYTICS,
        export_format=Report.ExportFormat.PDF,
    )
    api_client.force_authenticate(user=hospital_admin_user)
    res = api_client.get(f"/api/reports/{ext_report.id}/")
    assert res.status_code == 404
