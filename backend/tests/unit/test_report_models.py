"""Unit tests for Report model string representation and defaults."""
import pytest
from apps.reports.models import Report


@pytest.mark.django_db
def test_report_model_str(org_metro, doctor_user):
    rep = Report.objects.create(
        organization=org_metro,
        generated_by=doctor_user,
        title="Monthly Summary",
        report_type=Report.ReportType.MONTHLY_PERFORMANCE,
        export_format=Report.ExportFormat.CSV,
    )
    assert str(rep) == "Monthly Summary (CSV)"
