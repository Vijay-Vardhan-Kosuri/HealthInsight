"""Report model storing generated PDF, CSV, and Excel healthcare reports."""
from common.models import UUIDTimeStampedModel
from django.conf import settings
from django.db import models


class Report(UUIDTimeStampedModel):
    """Persisted generated report with file artifact and preview payload."""

    class ReportType(models.TextChoices):
        PATIENT_SUMMARY = "PATIENT_SUMMARY", "Patient Summary Report"
        HEALTHCARE_ANALYTICS = "HEALTHCARE_ANALYTICS", "Healthcare Analytics Report"
        DISEASE_PREVALENCE = "DISEASE_PREVALENCE", "Disease Prevalence Report"
        ML_EVALUATION = "ML_EVALUATION", "ML Model Evaluation Report"
        DATA_QUALITY = "DATA_QUALITY", "Data Quality Report"
        RISK_DISTRIBUTION = "RISK_DISTRIBUTION", "Risk Distribution Report"
        MONTHLY_PERFORMANCE = "MONTHLY_PERFORMANCE", "Monthly Performance Report"

    class ExportFormat(models.TextChoices):
        PDF = "PDF", "PDF"
        CSV = "CSV", "CSV"
        XLSX = "XLSX", "Excel (XLSX)"

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports",
    )
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="generated_reports",
    )
    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports",
    )
    title = models.CharField(max_length=250)
    report_type = models.CharField(
        max_length=40, choices=ReportType.choices, db_index=True
    )
    export_format = models.CharField(
        max_length=10, choices=ExportFormat.choices, default=ExportFormat.PDF
    )
    file = models.FileField(upload_to="reports/%Y/%m/", blank=True)
    parameters = models.JSONField(default=dict, blank=True)
    summary_payload = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "reports"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.export_format})"
