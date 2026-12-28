"""Views for clinical records with RBAC, organization isolation, and audit trails."""
from common.permissions import (
    ROLE_DATA_ANALYST,
    ROLE_DOCTOR,
    ROLE_HOSPITAL_ADMIN,
    ROLE_PATIENT,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.audit.services import record_audit_event

from .models import (
    Allergy,
    ClinicalObservation,
    LaboratoryResult,
    MedicalCondition,
    Medication,
    PatientCondition,
    PatientMedication,
    PatientVisit,
)
from .serializers import (
    AllergySerializer,
    ClinicalObservationSerializer,
    LaboratoryResultSerializer,
    MedicalConditionSerializer,
    MedicationSerializer,
    PatientConditionSerializer,
    PatientMedicationSerializer,
    PatientVisitSerializer,
)


class BasePatientScopedViewSet(viewsets.ModelViewSet):
    """Base ViewSet enforcing patient/organization scoping and clinical write permissions."""

    permission_classes = [IsAuthenticated]
    audit_resource_type = "ClinicalRecord"

    def check_permissions(self, request):
        super().check_permissions(request)
        user = request.user
        if user_has_role(user, ROLE_DATA_ANALYST) and not user_has_role(
            user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN, ROLE_DOCTOR
        ):
            self.permission_denied(
                request,
                message="Data Analysts cannot access identifiable patient clinical records.",
            )
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            if not user_has_role(user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN, ROLE_DOCTOR):
                self.permission_denied(
                    request,
                    message="Only authorized clinicians or administrators can modify clinical records.",
                )

    def _scope_queryset(self, qs):
        user = self.request.user
        if user_has_role(user, ROLE_SUPER_ADMIN):
            return qs
        if user_has_role(user, ROLE_PATIENT):
            return qs.filter(patient__user=user)
        if user.organization_id:
            return qs.filter(patient__organization_id=user.organization_id)
        return qs.none()


class MedicalConditionViewSet(viewsets.ModelViewSet):
    queryset = MedicalCondition.objects.all()
    serializer_class = MedicalConditionSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["icd10_code", "name", "category"]


class MedicationCatalogViewSet(viewsets.ModelViewSet):
    queryset = Medication.objects.all()
    serializer_class = MedicationSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "generic_name", "drug_class"]


class PatientConditionViewSet(BasePatientScopedViewSet):
    serializer_class = PatientConditionSerializer
    filterset_fields = ["patient", "severity", "status"]
    search_fields = ["condition__name", "condition__icd10_code"]

    def get_queryset(self):
        return self._scope_queryset(
            PatientCondition.objects.select_related("patient", "condition")
        )

    def perform_create(self, serializer):
        obj = serializer.save(recorded_by=self.request.user)
        record_audit_event(
            request=self.request,
            action="CREATE_PATIENT_CONDITION",
            resource_type="PatientCondition",
            resource_id=str(obj.id),
        )


class AllergyViewSet(BasePatientScopedViewSet):
    serializer_class = AllergySerializer
    filterset_fields = ["patient", "severity", "is_active"]
    search_fields = ["allergen", "reaction"]

    def get_queryset(self):
        return self._scope_queryset(Allergy.objects.select_related("patient"))

    def perform_create(self, serializer):
        obj = serializer.save(recorded_by=self.request.user)
        record_audit_event(
            request=self.request,
            action="CREATE_ALLERGY",
            resource_type="Allergy",
            resource_id=str(obj.id),
        )


class PatientMedicationViewSet(BasePatientScopedViewSet):
    serializer_class = PatientMedicationSerializer
    filterset_fields = ["patient", "is_active"]
    search_fields = ["medication__name", "dosage"]

    def get_queryset(self):
        return self._scope_queryset(
            PatientMedication.objects.select_related("patient", "medication")
        )

    def perform_create(self, serializer):
        obj = serializer.save(prescribed_by=self.request.user)
        record_audit_event(
            request=self.request,
            action="PRESCRIBE_MEDICATION",
            resource_type="PatientMedication",
            resource_id=str(obj.id),
        )


class ClinicalObservationViewSet(BasePatientScopedViewSet):
    serializer_class = ClinicalObservationSerializer
    filterset_fields = ["patient", "observation_type"]
    search_fields = ["observation_type", "notes"]

    def get_queryset(self):
        return self._scope_queryset(
            ClinicalObservation.objects.select_related("patient", "recorded_by")
        )

    def perform_create(self, serializer):
        obj = serializer.save(recorded_by=self.request.user)
        record_audit_event(
            request=self.request,
            action="CREATE_CLINICAL_OBSERVATION",
            resource_type="ClinicalObservation",
            resource_id=str(obj.id),
        )


class PatientVisitViewSet(BasePatientScopedViewSet):
    serializer_class = PatientVisitSerializer
    filterset_fields = ["patient", "visit_type", "status", "department"]
    search_fields = ["chief_complaint", "diagnosis_summary"]

    def get_queryset(self):
        return self._scope_queryset(
            PatientVisit.objects.select_related("patient", "doctor", "department")
        )

    def perform_create(self, serializer):
        obj = serializer.save(doctor=serializer.validated_data.get("doctor") or self.request.user)
        record_audit_event(
            request=self.request,
            action="CREATE_PATIENT_VISIT",
            resource_type="PatientVisit",
            resource_id=str(obj.id),
        )


class LaboratoryResultViewSet(BasePatientScopedViewSet):
    serializer_class = LaboratoryResultSerializer
    filterset_fields = ["patient", "is_abnormal", "test_code"]
    search_fields = ["test_name", "test_code"]

    def get_queryset(self):
        return self._scope_queryset(LaboratoryResult.objects.select_related("patient"))

    def perform_create(self, serializer):
        obj = serializer.save(ordered_by=self.request.user)
        record_audit_event(
            request=self.request,
            action="CREATE_LAB_RESULT",
            resource_type="LaboratoryResult",
            resource_id=str(obj.id),
        )
