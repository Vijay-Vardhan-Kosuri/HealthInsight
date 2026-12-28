"""Views for risk monitoring, segmentation summary, clinician review, and thresholds."""
from common.permissions import (
    ROLE_DATA_ANALYST,
    ROLE_DOCTOR,
    ROLE_HOSPITAL_ADMIN,
    ROLE_PATIENT,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from django.db.models import Count
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import record_audit_event

from .models import RiskMonitoringRecord, RiskThresholdConfig
from .serializers import RiskMonitoringRecordSerializer, RiskThresholdConfigSerializer


class RiskMonitoringViewSet(viewsets.ModelViewSet):
    """Manage patient risk segmentation, historical trends, and clinician reviews."""

    serializer_class = RiskMonitoringRecordSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["disease_type", "risk_level", "requires_review", "patient"]
    search_fields = ["patient__first_name", "patient__last_name", "patient__patient_code", "disease_type"]

    def get_queryset(self):
        user = self.request.user
        qs = RiskMonitoringRecord.objects.select_related("patient", "reviewed_by").all()
        if user_has_role(user, ROLE_SUPER_ADMIN):
            return qs
        if user_has_role(user, ROLE_PATIENT):
            return qs.filter(patient__user=user)
        if user.organization_id:
            return qs.filter(patient__organization_id=user.organization_id)
        return qs.none()

    @action(detail=False, methods=["get"])
    def summary(self, request):
        """Return risk level distribution and pending review counts."""
        qs = self.get_queryset()
        by_level = list(qs.values("risk_level").annotate(count=Count("id")).order_by("risk_level"))
        by_disease = list(
            qs.values("disease_type", "risk_level").annotate(count=Count("id")).order_by("disease_type")
        )
        pending_reviews = qs.filter(requires_review=True).count()
        return Response(
            {
                "total_records": qs.count(),
                "pending_reviews": pending_reviews,
                "distribution": by_level,
                "by_disease": by_disease,
            }
        )

    @action(detail=True, methods=["post"], url_path="mark-reviewed")
    def mark_reviewed(self, request, pk=None):
        if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_DOCTOR):
            self.permission_denied(request, message="Only clinicians can mark risk records reviewed.")
        record = self.get_object()
        record.requires_review = False
        record.reviewed_by = request.user
        record.reviewed_at = timezone.now()
        if "notes" in request.data:
            record.notes = request.data["notes"]
        record.save(update_fields=["requires_review", "reviewed_by", "reviewed_at", "notes", "updated_at"])
        record_audit_event(
            request=request,
            action="REVIEW_RISK_RECORD",
            resource_type="RiskMonitoringRecord",
            resource_id=str(record.id),
        )
        return Response(RiskMonitoringRecordSerializer(record).data)


class RiskThresholdViewSet(viewsets.ModelViewSet):
    """Configure risk segmentation thresholds."""

    serializer_class = RiskThresholdConfigSerializer
    permission_classes = [IsAuthenticated]

    def check_permissions(self, request):
        super().check_permissions(request)
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN, ROLE_DOCTOR):
                self.permission_denied(request, message="Not authorized to configure risk thresholds.")

    def get_queryset(self):
        user = self.request.user
        if user_has_role(user, ROLE_SUPER_ADMIN):
            return RiskThresholdConfig.objects.all()
        if user_has_role(user, ROLE_DATA_ANALYST, ROLE_HOSPITAL_ADMIN, ROLE_DOCTOR):
            return RiskThresholdConfig.objects.filter(
                organization_id=user.organization_id
            ) | RiskThresholdConfig.objects.filter(organization__isnull=True)
        return RiskThresholdConfig.objects.none()

    def perform_create(self, serializer):
        serializer.save(
            updated_by=self.request.user,
            organization=self.request.user.organization,
        )
