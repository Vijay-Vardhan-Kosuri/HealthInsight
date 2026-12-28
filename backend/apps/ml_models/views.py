"""Views for ML model registry, training, activation, and comparison."""
from common.permissions import (
    ROLE_DATA_ANALYST,
    ROLE_DOCTOR,
    ROLE_HOSPITAL_ADMIN,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import record_audit_event

from .models import MLModel, ModelVersion
from .serializers import MLModelSerializer, ModelVersionSerializer
from .services import train_and_register_model


class MLModelViewSet(viewsets.ReadOnlyModelViewSet):
    """List registered ML models, trigger training, activate versions, and compare models."""

    queryset = MLModel.objects.prefetch_related("versions__metrics").all()
    serializer_class = MLModelSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["disease_type", "algorithm", "is_active"]

    def check_permissions(self, request):
        super().check_permissions(request)
        if not user_has_role(
            request.user,
            ROLE_SUPER_ADMIN,
            ROLE_HOSPITAL_ADMIN,
            ROLE_DOCTOR,
            ROLE_DATA_ANALYST,
        ):
            self.permission_denied(request, message="Not authorized to view ML models.")

    @action(detail=False, methods=["get"])
    def versions(self, request):
        """List all trained ModelVersion records with metrics."""
        qs = ModelVersion.objects.select_related("ml_model", "metrics").all()
        disease = request.query_params.get("disease_type")
        if disease:
            qs = qs.filter(ml_model__disease_type=disease.upper())
        return Response(ModelVersionSerializer(qs, many=True).data)

    @action(detail=False, methods=["post"])
    def train(self, request):
        """Train a new model version for a specific disease and algorithm."""
        if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_DATA_ANALYST):
            self.permission_denied(
                request, message="Only Super Admins and Data Analysts can train ML models."
            )
        disease_type = request.data.get("disease_type", "DIABETES")
        algorithm = request.data.get("algorithm", "random_forest")
        dataset_id = request.data.get("dataset_id")
        set_production = bool(request.data.get("set_production", True))

        try:
            mv = train_and_register_model(
                disease_type=disease_type,
                algorithm=algorithm,
                dataset_id=dataset_id,
                trained_by=request.user,
                set_production=set_production,
            )
        except Exception as exc:
            return Response(
                {"error": {"code": "training_failed", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        record_audit_event(
            request=request,
            action="TRAIN_ML_MODEL",
            resource_type="ModelVersion",
            resource_id=str(mv.id),
            details={"disease": disease_type, "algorithm": algorithm, "version": mv.version},
        )
        return Response(ModelVersionSerializer(mv).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["post"], url_path="activate-version")
    def activate_version(self, request):
        """Promote a trained ModelVersion to production for its disease scope."""
        if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_DATA_ANALYST):
            self.permission_denied(request, message="Not authorized to activate model versions.")
        version_id = request.data.get("version_id")
        mv = ModelVersion.objects.select_related("ml_model").filter(id=version_id).first()
        if not mv:
            return Response(
                {"error": {"code": "not_found", "message": "Model version not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        ModelVersion.objects.filter(
            ml_model__disease_type=mv.ml_model.disease_type, is_production=True
        ).update(is_production=False)
        mv.is_production = True
        mv.save(update_fields=["is_production", "updated_at"])
        record_audit_event(
            request=request,
            action="ACTIVATE_ML_MODEL",
            resource_type="ModelVersion",
            resource_id=str(mv.id),
        )
        return Response(ModelVersionSerializer(mv).data)

    @action(detail=False, methods=["get"])
    def compare(self, request):
        """Compare all trained models for a given disease_type."""
        disease = request.query_params.get("disease_type", "").upper()
        qs = ModelVersion.objects.select_related("ml_model", "metrics").all()
        if disease:
            qs = qs.filter(ml_model__disease_type=disease)
        return Response(ModelVersionSerializer(qs[:30], many=True).data)
