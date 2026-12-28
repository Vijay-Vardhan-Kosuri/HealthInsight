"""Views for uploading, validating, previewing, and managing analytical datasets."""
import pandas as pd
from common.permissions import (
    ROLE_DATA_ANALYST,
    ROLE_DOCTOR,
    ROLE_HOSPITAL_ADMIN,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import record_audit_event

from .models import UploadedDataset
from .serializers import UploadedDatasetSerializer
from .services import validate_and_profile_dataset


class UploadedDatasetViewSet(viewsets.ModelViewSet):
    """Manage CSV datasets for EDA and ML training."""

    serializer_class = UploadedDatasetSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    search_fields = ["name", "description"]
    filterset_fields = ["status", "is_validated", "is_deidentified"]

    def check_permissions(self, request):
        super().check_permissions(request)
        if not user_has_role(
            request.user,
            ROLE_SUPER_ADMIN,
            ROLE_HOSPITAL_ADMIN,
            ROLE_DOCTOR,
            ROLE_DATA_ANALYST,
        ):
            self.permission_denied(request, message="Not authorized to access datasets.")

    def get_queryset(self):
        user = self.request.user
        qs = UploadedDataset.objects.prefetch_related("columns").all()
        if user_has_role(user, ROLE_SUPER_ADMIN):
            return qs
        if user.organization_id:
            return qs.filter(organization_id=user.organization_id) | qs.filter(
                organization__isnull=True
            )
        return qs.filter(uploaded_by=user)

    def perform_create(self, serializer):
        file_obj = self.request.FILES.get("file")
        if file_obj and not file_obj.name.lower().endswith(".csv"):
            from rest_framework.exceptions import ValidationError

            raise ValidationError({"file": "Only CSV files are supported."})
        dataset = serializer.save(
            uploaded_by=self.request.user,
            organization=self.request.user.organization,
        )
        validate_and_profile_dataset(dataset)
        record_audit_event(
            request=self.request,
            action="UPLOAD_DATASET",
            resource_type="UploadedDataset",
            resource_id=str(dataset.id),
            details={"name": dataset.name, "rows": dataset.row_count},
        )

    @action(detail=True, methods=["post"])
    def validate(self, request, pk=None):
        """Re-run schema and quality validation on an uploaded dataset."""
        dataset = self.get_object()
        validate_and_profile_dataset(dataset)
        return Response(UploadedDatasetSerializer(dataset).data)

    @action(detail=True, methods=["get"])
    def preview(self, request, pk=None):
        """Return the first 25 rows of the CSV dataset."""
        dataset = self.get_object()
        try:
            df = pd.read_csv(dataset.file.path, nrows=25)
            records = df.where(pd.notnull(df), None).to_dict(orient="records")
            return Response({"columns": list(df.columns), "rows": records})
        except Exception as exc:
            return Response(
                {"error": {"code": "preview_failed", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )
