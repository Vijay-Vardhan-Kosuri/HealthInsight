"""Serializers for Report records."""
from rest_framework import serializers

from .models import Report


class ReportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.CharField(
        source="generated_by.full_name", read_only=True, default=""
    )
    patient_name = serializers.CharField(source="patient.full_name", read_only=True, default="")

    class Meta:
        model = Report
        fields = [
            "id",
            "organization",
            "generated_by",
            "generated_by_name",
            "patient",
            "patient_name",
            "title",
            "report_type",
            "export_format",
            "file",
            "summary_payload",
            "created_at",
        ]
        read_only_fields = fields
