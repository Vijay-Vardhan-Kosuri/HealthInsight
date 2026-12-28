"""Models for uploaded analytical datasets and their column profiles."""
from common.models import UUIDTimeStampedModel
from django.conf import settings
from django.db import models


class UploadedDataset(UUIDTimeStampedModel):
    """Stores metadata and validation status for uploaded CSV healthcare datasets."""

    class ValidationStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        VALIDATED = "VALIDATED", "Validated"
        INVALID = "INVALID", "Invalid"

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="datasets",
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_datasets",
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to="datasets/%Y/%m/")
    row_count = models.PositiveIntegerField(default=0)
    column_count = models.PositiveIntegerField(default=0)
    file_size_bytes = models.PositiveBigIntegerField(default=0)
    is_validated = models.BooleanField(default=False)
    is_deidentified = models.BooleanField(default=True)
    status = models.CharField(
        max_length=20, choices=ValidationStatus.choices, default=ValidationStatus.PENDING
    )
    validation_errors = models.JSONField(default=list, blank=True)

    class Meta:
        db_table = "uploaded_datasets"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} ({self.row_count} rows)"


class DatasetColumn(UUIDTimeStampedModel):
    """Column-level metadata and data quality metrics for an UploadedDataset."""

    dataset = models.ForeignKey(
        UploadedDataset,
        on_delete=models.CASCADE,
        related_name="columns",
    )
    name = models.CharField(max_length=150)
    inferred_dtype = models.CharField(max_length=60)
    null_count = models.PositiveIntegerField(default=0)
    null_percentage = models.FloatField(default=0.0)
    unique_count = models.PositiveIntegerField(default=0)
    sample_values = models.JSONField(default=list, blank=True)

    class Meta:
        db_table = "dataset_columns"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["dataset", "name"],
                name="unique_column_per_dataset",
            )
        ]

    def __str__(self) -> str:
        return f"{self.dataset.name}.{self.name}"
