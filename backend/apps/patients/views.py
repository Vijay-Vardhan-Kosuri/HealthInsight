"""Patient management views with strict RBAC, organization isolation, and audit logging."""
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
from apps.notifications.services import create_notification

from .models import Patient, PatientContact
from .serializers import (
    PatientContactSerializer,
    PatientDocumentSerializer,
    PatientSerializer,
)


class PatientViewSet(viewsets.ModelViewSet):
    """CRUD, archiving, contact updates, and clinical summary for patients."""

    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["patient_code", "first_name", "last_name", "contact__phone", "contact__email"]
    filterset_fields = ["organization", "department", "sex", "blood_group", "status", "is_archived"]
    ordering_fields = ["created_at", "last_name", "date_of_birth", "bmi"]

    def check_permissions(self, request):
        super().check_permissions(request)
        user = request.user
        # Data Analysts cannot access identifiable patient records
        if user_has_role(user, ROLE_DATA_ANALYST) and not user_has_role(
            user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN, ROLE_DOCTOR
        ):
            self.permission_denied(
                request,
                message="Data Analysts cannot access identifiable patient records.",
            )
        if request.method == "POST" and not user_has_role(
            user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN, ROLE_DOCTOR
        ):
            self.permission_denied(request, message="You do not have permission to register patients.")
        if request.method == "DELETE" and not user_has_role(
            user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN
        ):
            self.permission_denied(request, message="Only administrators can delete patient records.")

    def get_queryset(self):
        user = self.request.user
        qs = Patient.objects.select_related(
            "organization", "department", "assigned_doctor", "contact"
        ).all()
        if user_has_role(user, ROLE_SUPER_ADMIN):
            return qs
        if user_has_role(user, ROLE_PATIENT):
            return qs.filter(user=user)
        if user.organization_id:
            return qs.filter(organization_id=user.organization_id)
        return qs.none()

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        record_audit_event(
            request=request,
            action="VIEW_PATIENT",
            resource_type="Patient",
            resource_id=str(instance.id),
            details={"patient_code": instance.patient_code},
        )
        return super().retrieve(request, *args, **kwargs)

    def perform_create(self, serializer):
        user = self.request.user
        if not user_has_role(user, ROLE_SUPER_ADMIN) and user.organization_id:
            patient = serializer.save(organization=user.organization)
        else:
            patient = serializer.save()
        record_audit_event(
            request=self.request,
            action="CREATE_PATIENT",
            resource_type="Patient",
            resource_id=str(patient.id),
            details={"patient_code": patient.patient_code},
        )
        create_notification(
            user=user,
            title="New Patient Registered",
            message=f"Patient {patient.full_name} ({patient.patient_code}) has been registered.",
            category="PATIENT",
        )

    def perform_update(self, serializer):
        user = self.request.user
        if user_has_role(user, ROLE_PATIENT) and not user_has_role(
            user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN, ROLE_DOCTOR
        ):
            self.permission_denied(
                self.request,
                message="Patients may only update contact details via update-contact.",
            )
        patient = serializer.save()
        record_audit_event(
            request=self.request,
            action="UPDATE_PATIENT",
            resource_type="Patient",
            resource_id=str(patient.id),
            details={"patient_code": patient.patient_code},
        )

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN):
            self.permission_denied(request, message="Only administrators can archive patients.")
        patient = self.get_object()
        patient.archive()
        record_audit_event(
            request=request,
            action="ARCHIVE_PATIENT",
            resource_type="Patient",
            resource_id=str(patient.id),
        )
        return Response(PatientSerializer(patient).data)

    @action(detail=True, methods=["post"])
    def restore(self, request, pk=None):
        if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN):
            self.permission_denied(request, message="Only administrators can restore patients.")
        patient = self.get_object()
        patient.restore()
        record_audit_event(
            request=request,
            action="RESTORE_PATIENT",
            resource_type="Patient",
            resource_id=str(patient.id),
        )
        return Response(PatientSerializer(patient).data)

    @action(detail=True, methods=["patch"], url_path="update-contact")
    def update_contact(self, request, pk=None):
        """Allow patients (for themselves) or clinical staff to update contact details."""
        patient = self.get_object()
        contact, _ = PatientContact.objects.get_or_create(patient=patient)
        serializer = PatientContactSerializer(contact, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        record_audit_event(
            request=request,
            action="UPDATE_PATIENT_CONTACT",
            resource_type="Patient",
            resource_id=str(patient.id),
        )
        return Response(serializer.data)

    @action(detail=True, methods=["get", "post"])
    def documents(self, request, pk=None):
        patient = self.get_object()
        if request.method == "GET":
            docs = patient.documents.all()
            return Response(PatientDocumentSerializer(docs, many=True).data)
        if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN, ROLE_DOCTOR):
            self.permission_denied(request, message="Only clinical staff can upload documents.")
        serializer = PatientDocumentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        doc = serializer.save(patient=patient, uploaded_by=request.user)
        record_audit_event(
            request=request,
            action="UPLOAD_PATIENT_DOCUMENT",
            resource_type="PatientDocument",
            resource_id=str(doc.id),
        )
        return Response(PatientDocumentSerializer(doc).data, status=status.HTTP_201_CREATED)
