"""Serializers for UploadedDataset and DatasetColumn."""
from rest_framework import serializers

from .models import DatasetColumn, UploadedDataset


class DatasetColumnSerializer(serializers.ModelSerializer):
    class Meta:
        model = DatasetColumn
        fields = [
            "id",
            "name",
            "inferred_dtype",
            "null_count",
            "null_percentage",
            "unique_count",
            "sample_values",
        ]


class UploadedDatasetSerializer(serializers.ModelSerializer):
    columns = DatasetColumnSerializer(many=True, read_only=True)
    uploaded_by_name = serializers.CharField(
        source="uploaded_by.full_name", read_only=True, default=""
    )

    class Meta:
        model = UploadedDataset
        fields = [
            "id",
            "organization",
            "uploaded_by",
            "uploaded_by_name",
            "name",
            "description",
            "file",
            "row_count",
            "column_count",
            "file_size_bytes",
            "is_validated",
            "is_deidentified",
            "status",
            "validation_errors",
            "columns",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "uploaded_by",
            "row_count",
            "column_count",
            "file_size_bytes",
            "is_validated",
            "status",
            "validation_errors",
            "created_at",
            "updated_at",
        ]
