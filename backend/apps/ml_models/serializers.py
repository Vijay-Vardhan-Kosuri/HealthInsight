"""Serializers for ML models, versions, and metrics."""
from rest_framework import serializers

from .models import MLModel, ModelMetric, ModelVersion


class ModelMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = ModelMetric
        fields = [
            "id",
            "accuracy",
            "precision",
            "recall",
            "f1_score",
            "roc_auc",
            "sensitivity",
            "specificity",
            "brier_score",
            "cv_roc_auc_mean",
            "cv_roc_auc_std",
            "confusion_matrix",
            "subgroup_metrics",
        ]


class ModelVersionSerializer(serializers.ModelSerializer):
    disease_type = serializers.CharField(source="ml_model.disease_type", read_only=True)
    algorithm = serializers.CharField(source="ml_model.algorithm", read_only=True)
    model_name = serializers.CharField(source="ml_model.name", read_only=True)
    metrics = ModelMetricSerializer(read_only=True)

    class Meta:
        model = ModelVersion
        fields = [
            "id",
            "ml_model",
            "model_name",
            "disease_type",
            "algorithm",
            "version",
            "training_dataset",
            "train_samples",
            "test_samples",
            "is_production",
            "metrics",
            "created_at",
        ]


class MLModelSerializer(serializers.ModelSerializer):
    latest_version = serializers.SerializerMethodField()

    class Meta:
        model = MLModel
        fields = [
            "id",
            "name",
            "disease_type",
            "algorithm",
            "description",
            "is_active",
            "latest_version",
            "created_at",
        ]

    def get_latest_version(self, obj: MLModel):
        v = ModelVersion.objects.filter(ml_model=obj).select_related("metrics").first()
        return ModelVersionSerializer(v).data if v else None
