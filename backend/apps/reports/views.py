"""Views for report generation, preview, download, and deletion."""
from common.permissions import (
    ROLE_DATA_ANALYST,
    ROLE_DOCTOR,
    ROLE_HOSPITAL_ADMIN,
    ROLE_PATIENT,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from django.http import FileResponse
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import record_audit_event
from apps.notifications.services import create_notification

from .models import Report
from .serializers import ReportSerializer
from .services import generate_report_artifact


class ReportViewSet(viewsets.ModelViewSet):
    """Generate, preview, download, and manage healthcare reports."""

    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["report_type", "export_format"]
    search_fields = ["title", "report_type"]

    def get_queryset(self):
        user = self.request.user
        qs = Report.objects.select_related("generated_by", "patient", "organization").all()
        if user_has_role(user, ROLE_SUPER_ADMIN):
            return qs
        if user_has_role(user, ROLE_PATIENT):
            return qs.filter(patient__user=user)
        if user.organization_id:
            return qs.filter(organization_id=user.organization_id) | qs.filter(generated_by=user)
        return qs.filter(generated_by=user)

    def check_permissions(self, request):
        super().check_permissions(request)
        if request.method == "DELETE" and not user_has_role(
            request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN
        ):
            self.permission_denied(request, message="Only administrators can delete reports.")

    @action(detail=False, methods=["post"])
    def generate(self, request):
        """Generate a new PDF, CSV, or Excel report."""
        if not user_has_role(
            request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN, ROLE_DOCTOR, ROLE_DATA_ANALYST
        ):
            self.permission_denied(request, message="Not authorized to generate reports.")

        report_type = request.data.get("report_type", Report.ReportType.HEALTHCARE_ANALYTICS)
        export_format = request.data.get("export_format", Report.ExportFormat.PDF)
        title = request.data.get("title")
        patient_id = request.data.get("patient_id")

        try:
            report = generate_report_artifact(
                user=request.user,
                report_type=report_type,
                export_format=export_format,
                title=title,
                patient_id=patient_id,
            )
        except Exception as exc:
            return Response(
                {"error": {"code": "report_generation_failed", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        record_audit_event(
            request=request,
            action="GENERATE_REPORT",
            resource_type="Report",
            resource_id=str(report.id),
            details={"report_type": report_type, "format": export_format},
        )
        create_notification(
            user=request.user,
            title="Report Generated",
            message=f"'{report.title}' ({report.export_format}) is ready for download.",
            category="REPORT",
        )
        return Response(ReportSerializer(report).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def preview(self, request, pk=None):
        report = self.get_object()
        return Response(
            {
                "id": str(report.id),
                "title": report.title,
                "report_type": report.report_type,
                "export_format": report.export_format,
                "summary_payload": report.summary_payload,
                "created_at": report.created_at,
            }
        )

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        report = self.get_object()
        if not report.file:
            return Response(
                {"error": {"code": "file_missing", "message": "Report file not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        record_audit_event(
            request=request,
            action="DOWNLOAD_REPORT",
            resource_type="Report",
            resource_id=str(report.id),
        )
        ext = report.export_format.lower()
        return FileResponse(
            report.file.open("rb"),
            as_attachment=True,
            filename=f"{report.report_type.lower()}.{ext}",
        )
