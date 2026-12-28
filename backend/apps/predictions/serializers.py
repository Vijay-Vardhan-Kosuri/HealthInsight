"""Serializers for PredictionRecord and prediction requests."""
from rest_framework import serializers

from .models import PredictionRecord


class PredictionRecordSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True, default="")
    patient_code = serializers.CharField(source="patient.patient_code", read_only=True, default="")
    model_version_tag = serializers.CharField(source="model_version.version", read_only=True)
    algorithm = serializers.CharField(source="model_version.ml_model.algorithm", read_only=True)
    requested_by_name = serializers.CharField(
        source="requested_by.full_name", read_only=True, default=""
    )
    reviewed_by_name = serializers.CharField(
        source="reviewed_by.full_name", read_only=True, default=""
    )

    class Meta:
        model = PredictionRecord
        fields = [
            "id",
            "patient",
            "patient_name",
            "patient_code",
            "requested_by",
            "requested_by_name",
            "model_version",
            "model_version_tag",
            "algorithm",
            "disease_type",
            "input_features",
            "risk_category",
            "probability",
            "contributing_features",
            "disclaimer",
            "clinician_reviewed",
            "reviewed_by",
            "reviewed_by_name",
            "review_notes",
            "approved_for_patient",
            "predicted_at",
        ]
        read_only_fields = fields


class RunPredictionRequestSerializer(serializers.Serializer):
    patient_id = serializers.UUIDField(required=False, allow_null=True)
    disease_type = serializers.ChoiceField(
        choices=["DIABETES", "CARDIOVASCULAR", "HYPERTENSION", "CKD"]
    )
    model_version_id = serializers.UUIDField(required=False, allow_null=True)
    features = serializers.DictField()
