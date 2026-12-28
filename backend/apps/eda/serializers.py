"""Serializers for EDA jobs and results."""
from rest_framework import serializers

from .models import AnalysisJob, AnalysisResult


class AnalysisResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisResult
        fields = [
            "id",
            "summary_stats",
            "missing_values",
            "duplicate_count",
            "outliers",
            "correlation_matrix",
            "categorical_distributions",
            "histograms",
            "data_quality_score",
            "created_at",
        ]


class AnalysisJobSerializer(serializers.ModelSerializer):
    dataset_name = serializers.CharField(source="dataset.name", read_only=True)
    result = AnalysisResultSerializer(read_only=True)

    class Meta:
        model = AnalysisJob
        fields = [
            "id",
            "dataset",
            "dataset_name",
            "created_by",
            "job_type",
            "status",
            "target_column",
            "error_message",
            "completed_at",
            "result",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "created_by",
            "status",
            "error_message",
            "completed_at",
            "created_at",
        ]
