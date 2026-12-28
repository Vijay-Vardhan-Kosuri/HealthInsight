"""Views for running ML risk predictions, listing history, and clinician review."""
from common.permissions import (
    ROLE_DATA_ANALYST,
    ROLE_DOCTOR,
    ROLE_HOSPITAL_ADMIN,
    ROLE_PATIENT,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import record_audit_event
from apps.ml_models.models import ModelVersion
from apps.ml_models.services import train_and_register_model
from apps.patients.models import Patient
from apps.risk_monitoring.models import RiskMonitoringRecord
from ml.inference.predictor import predict_risk

from .models import PredictionRecord
from .serializers import PredictionRecordSerializer, RunPredictionRequestSerializer


class PredictionViewSet(viewsets.ReadOnlyModelViewSet):
    """View prediction history, run new ML risk predictions, and record clinician review."""

    serializer_class = PredictionRecordSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["disease_type", "risk_category", "clinician_reviewed", "approved_for_patient", "patient"]
    search_fields = ["patient__first_name", "patient__last_name", "patient__patient_code", "disease_type"]

    def get_queryset(self):
        user = self.request.user
        qs = PredictionRecord.objects.select_related(
            "patient", "model_version__ml_model", "requested_by", "reviewed_by"
        ).all()
        if user_has_role(user, ROLE_SUPER_ADMIN):
            return qs
        if user_has_role(user, ROLE_PATIENT):
            return qs.filter(patient__user=user, approved_for_patient=True)
        if user_has_role(user, ROLE_DATA_ANALYST) and not user_has_role(
            user, ROLE_HOSPITAL_ADMIN, ROLE_DOCTOR
        ):
            return qs.filter(patient__isnull=True) | qs.filter(
                patient__organization_id=user.organization_id
            )
        if user.organization_id:
            return qs.filter(patient__organization_id=user.organization_id) | qs.filter(
                requested_by=user
            )
        return qs.filter(requested_by=user)

    @action(detail=False, methods=["post"])
    def run(self, request):
        """Execute a clinically scoped ML risk prediction and store the result."""
        if not user_has_role(
            request.user, ROLE_SUPER_ADMIN, ROLE_DOCTOR, ROLE_HOSPITAL_ADMIN, ROLE_DATA_ANALYST
        ):
            self.permission_denied(request, message="Not authorized to request predictions.")

        req_serializer = RunPredictionRequestSerializer(data=request.data)
        req_serializer.is_valid(raise_exception=True)
        data = req_serializer.validated_data

        disease_type = data["disease_type"].upper()
        patient = None
        if data.get("patient_id"):
            patient = Patient.objects.filter(id=data["patient_id"]).first()
            if not patient:
                return Response(
                    {"error": {"code": "patient_not_found", "message": "Patient not found."}},
                    status=status.HTTP_404_NOT_FOUND,
                )
            if not user_has_role(request.user, ROLE_SUPER_ADMIN) and (
                patient.organization_id != request.user.organization_id
            ):
                self.permission_denied(
                    request, message="Cannot run predictions for patients outside your organization."
                )

        mv = None
        if data.get("model_version_id"):
            mv = ModelVersion.objects.select_related("ml_model").filter(
                id=data["model_version_id"], ml_model__disease_type=disease_type
            ).first()
        if mv is None:
            mv = (
                ModelVersion.objects.select_related("ml_model")
                .filter(ml_model__disease_type=disease_type, is_production=True)
                .first()
            )
        if mv is None:
            mv = train_and_register_model(
                disease_type=disease_type,
                algorithm="random_forest",
                trained_by=request.user,
                set_production=True,
            )

        try:
            output = predict_risk(mv.artifact_path, data["features"])
        except ValueError as exc:
            return Response(
                {"error": {"code": "invalid_features", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        record = PredictionRecord.objects.create(
            patient=patient,
            requested_by=request.user,
            model_version=mv,
            disease_type=disease_type,
            input_features=data["features"],
            risk_category=output["risk_category"],
            probability=output["probability"],
            contributing_features=output["contributing_features"],
            disclaimer=output["disclaimer"],
        )

        if patient is not None:
            RiskMonitoringRecord.objects.create(
                patient=patient,
                disease_type=disease_type,
                risk_level=output["risk_category"],
                risk_score=output["probability"],
                requires_review=output["risk_category"] in ("HIGH", "CRITICAL"),
                notes=f"Auto-segmented from {mv.ml_model.algorithm} ({mv.version}) prediction.",
            )

        record_audit_event(
            request=request,
            action="RUN_RISK_PREDICTION",
            resource_type="PredictionRecord",
            resource_id=str(record.id),
            details={
                "disease_type": disease_type,
                "risk_category": record.risk_category,
                "probability": record.probability,
            },
        )
        return Response(PredictionRecordSerializer(record).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def review(self, request, pk=None):
        """Record clinician review and optionally approve prediction for patient access."""
        if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_DOCTOR):
            self.permission_denied(request, message="Only clinicians can review predictions.")
        record = self.get_object()
        record.clinician_reviewed = True
        record.reviewed_by = request.user
        record.review_notes = request.data.get("review_notes", "")
        record.approved_for_patient = bool(request.data.get("approved_for_patient", False))
        record.save(
            update_fields=[
                "clinician_reviewed",
                "reviewed_by",
                "review_notes",
                "approved_for_patient",
                "updated_at",
            ]
        )
        record_audit_event(
            request=request,
            action="REVIEW_PREDICTION",
            resource_type="PredictionRecord",
            resource_id=str(record.id),
            details={"approved_for_patient": record.approved_for_patient},
        )
        return Response(PredictionRecordSerializer(record).data)
