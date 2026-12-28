"""Serializers for risk monitoring and threshold configuration."""
from rest_framework import serializers

from .models import RiskMonitoringRecord, RiskThresholdConfig


class RiskThresholdConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiskThresholdConfig
        fields = [
            "id",
            "organization",
            "disease_type",
            "moderate_threshold",
            "high_threshold",
            "critical_threshold",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_at"]


class RiskMonitoringRecordSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_code = serializers.CharField(source="patient.patient_code", read_only=True)
    reviewed_by_name = serializers.CharField(
        source="reviewed_by.full_name", read_only=True, default=""
    )

    class Meta:
        model = RiskMonitoringRecord
        fields = [
            "id",
            "patient",
            "patient_name",
            "patient_code",
            "disease_type",
            "risk_level",
            "risk_score",
            "requires_review",
            "reviewed_by",
            "reviewed_by_name",
            "reviewed_at",
            "notes",
            "recorded_at",
        ]
        read_only_fields = ["id", "reviewed_by", "reviewed_at", "recorded_at"]
