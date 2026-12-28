"""PredictionRecord model storing ML inference outputs, disclaimers, and clinician review."""
from common.models import UUIDTimeStampedModel
from django.conf import settings
from django.db import models
from django.utils import timezone


class PredictionRecord(UUIDTimeStampedModel):
    """Persisted ML health-risk screening prediction."""

    class RiskCategory(models.TextChoices):
        LOW = "LOW", "Low Risk"
        MODERATE = "MODERATE", "Moderate Risk"
        HIGH = "HIGH", "High Risk"
        CRITICAL = "CRITICAL", "Critical Risk"

    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="predictions",
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="requested_predictions",
    )
    model_version = models.ForeignKey(
        "ml_models.ModelVersion",
        on_delete=models.PROTECT,
        related_name="predictions",
    )
    disease_type = models.CharField(max_length=32, db_index=True)
    input_features = models.JSONField(default=dict)
    risk_category = models.CharField(
        max_length=20, choices=RiskCategory.choices, db_index=True
    )
    probability = models.FloatField()
    contributing_features = models.JSONField(default=list)
    disclaimer = models.TextField()
    clinician_reviewed = models.BooleanField(default=False, db_index=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_predictions",
    )
    review_notes = models.TextField(blank=True)
    approved_for_patient = models.BooleanField(default=False, db_index=True)
    predicted_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = "prediction_records"
        ordering = ["-predicted_at"]
        indexes = [
            models.Index(fields=["disease_type", "risk_category"]),
            models.Index(fields=["patient", "approved_for_patient"]),
        ]

    def __str__(self) -> str:
        return f"{self.disease_type} - {self.risk_category} ({self.probability:.2%})"
