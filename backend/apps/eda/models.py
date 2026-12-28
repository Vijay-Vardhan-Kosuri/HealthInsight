"""Models for EDA jobs and computed statistical results."""
from common.models import UUIDTimeStampedModel
from django.conf import settings
from django.db import models


class AnalysisJob(UUIDTimeStampedModel):
    """Tracks an exploratory data analysis job on an UploadedDataset."""

    class JobType(models.TextChoices):
        FULL_EDA = "FULL_EDA", "Full EDA"
        DESCRIPTIVE = "DESCRIPTIVE", "Descriptive Statistics"
        CORRELATION = "CORRELATION", "Correlation Analysis"
        DATA_QUALITY = "DATA_QUALITY", "Data Quality Audit"

    class JobStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        RUNNING = "RUNNING", "Running"
        COMPLETED = "COMPLETED", "Completed"
        FAILED = "FAILED", "Failed"

    dataset = models.ForeignKey(
        "datasets.UploadedDataset",
        on_delete=models.CASCADE,
        related_name="analysis_jobs",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="eda_jobs",
    )
    job_type = models.CharField(max_length=30, choices=JobType.choices, default=JobType.FULL_EDA)
    status = models.CharField(
        max_length=20, choices=JobStatus.choices, default=JobStatus.PENDING, db_index=True
    )
    target_column = models.CharField(max_length=150, blank=True)
    error_message = models.TextField(blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "analysis_jobs"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"EDA {self.job_type} on {self.dataset.name} ({self.status})"


class AnalysisResult(UUIDTimeStampedModel):
    """Stores computed descriptive statistics, correlations, outliers, and quality score."""

    job = models.OneToOneField(
        AnalysisJob,
        on_delete=models.CASCADE,
        related_name="result",
    )
    summary_stats = models.JSONField(default=dict)
    missing_values = models.JSONField(default=dict)
    duplicate_count = models.PositiveIntegerField(default=0)
    outliers = models.JSONField(default=dict)
    correlation_matrix = models.JSONField(default=list)
    categorical_distributions = models.JSONField(default=dict)
    histograms = models.JSONField(default=dict)
    data_quality_score = models.FloatField(default=100.0)

    class Meta:
        db_table = "analysis_results"

    def __str__(self) -> str:
        return f"Result for {self.job_id} (Quality: {self.data_quality_score}%)"
