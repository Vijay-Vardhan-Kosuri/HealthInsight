"""Models for configurable risk thresholds and patient risk monitoring records."""
from common.models import UUIDTimeStampedModel
from django.conf import settings
from django.db import models
from django.utils import timezone


class RiskThresholdConfig(UUIDTimeStampedModel):
    """Configurable probability thresholds for risk segmentation."""

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="risk_thresholds",
    )
    disease_type = models.CharField(max_length=32, db_index=True)
    moderate_threshold = models.FloatField(default=0.25)
    high_threshold = models.FloatField(default=0.50)
    critical_threshold = models.FloatField(default=0.75)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "risk_threshold_configs"
        ordering = ["disease_type"]


class RiskMonitoringRecord(UUIDTimeStampedModel):
    """Tracks historical patient risk segments and clinician review state."""

    class RiskLevel(models.TextChoices):
        LOW = "LOW", "Low"
        MODERATE = "MODERATE", "Moderate"
        HIGH = "HIGH", "High"
        CRITICAL = "CRITICAL", "Critical"

    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.CASCADE,
        related_name="risk_monitoring_records",
    )
    disease_type = models.CharField(max_length=32, db_index=True)
    risk_level = models.CharField(max_length=20, choices=RiskLevel.choices, db_index=True)
    risk_score = models.FloatField()
    requires_review = models.BooleanField(default=False, db_index=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_risk_records",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    recorded_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = "risk_monitoring_records"
        ordering = ["-recorded_at"]
        indexes = [
            models.Index(fields=["patient", "disease_type", "recorded_at"]),
            models.Index(fields=["risk_level", "requires_review"]),
        ]
