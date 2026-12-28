"""Models for ML model registry, versions, and evaluation metrics."""
from common.models import UUIDTimeStampedModel
from django.conf import settings
from django.db import models


class MLModel(UUIDTimeStampedModel):
    """Clinically scoped machine learning model definition."""

    class DiseaseType(models.TextChoices):
        DIABETES = "DIABETES", "Diabetes Risk"
        CARDIOVASCULAR = "CARDIOVASCULAR", "Cardiovascular Risk"
        HYPERTENSION = "HYPERTENSION", "Hypertension Risk"
        CKD = "CKD", "Chronic Kidney Disease Risk"

    name = models.CharField(max_length=150)
    disease_type = models.CharField(max_length=32, choices=DiseaseType.choices, db_index=True)
    algorithm = models.CharField(max_length=60, db_index=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "ml_models"
        ordering = ["disease_type", "algorithm"]
        constraints = [
            models.UniqueConstraint(
                fields=["disease_type", "algorithm"],
                name="unique_ml_model_disease_algo",
            )
        ]

    def __str__(self) -> str:
        return f"{self.disease_type} - {self.algorithm}"


class ModelVersion(UUIDTimeStampedModel):
    """Trained, serialized version of an MLModel."""

    ml_model = models.ForeignKey(
        MLModel, on_delete=models.CASCADE, related_name="versions"
    )
    version = models.CharField(max_length=40, db_index=True)
    artifact_path = models.CharField(max_length=500)
    training_dataset = models.ForeignKey(
        "datasets.UploadedDataset",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="trained_model_versions",
    )
    train_samples = models.PositiveIntegerField(default=0)
    test_samples = models.PositiveIntegerField(default=0)
    is_production = models.BooleanField(default=False, db_index=True)
    trained_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="trained_models",
    )

    class Meta:
        db_table = "model_versions"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.ml_model} ({self.version})"


class ModelMetric(UUIDTimeStampedModel):
    """Evaluation metrics for a specific ModelVersion."""

    model_version = models.OneToOneField(
        ModelVersion, on_delete=models.CASCADE, related_name="metrics"
    )
    accuracy = models.FloatField()
    precision = models.FloatField()
    recall = models.FloatField()
    f1_score = models.FloatField()
    roc_auc = models.FloatField()
    sensitivity = models.FloatField(default=0.0)
    specificity = models.FloatField(default=0.0)
    brier_score = models.FloatField(default=0.0)
    cv_roc_auc_mean = models.FloatField(default=0.0)
    cv_roc_auc_std = models.FloatField(default=0.0)
    confusion_matrix = models.JSONField(default=dict)
    subgroup_metrics = models.JSONField(default=dict)

    class Meta:
        db_table = "model_metrics"
