"""Views for EDA job execution, comparison, and report download."""
import csv

from common.permissions import (
    ROLE_DATA_ANALYST,
    ROLE_DOCTOR,
    ROLE_HOSPITAL_ADMIN,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from django.http import HttpResponse
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import record_audit_event
from apps.datasets.models import UploadedDataset

from .models import AnalysisJob
from .serializers import AnalysisJobSerializer
from .services import compare_datasets_summary, run_eda_computation


class AnalysisJobViewSet(viewsets.ModelViewSet):
    """Create, list, inspect, and download Exploratory Data Analysis jobs."""

    serializer_class = AnalysisJobSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["dataset", "job_type", "status"]

    def check_permissions(self, request):
        super().check_permissions(request)
        if not user_has_role(
            request.user,
            ROLE_SUPER_ADMIN,
            ROLE_HOSPITAL_ADMIN,
            ROLE_DOCTOR,
            ROLE_DATA_ANALYST,
        ):
            self.permission_denied(request, message="Not authorized to run EDA.")

    def get_queryset(self):
        return AnalysisJob.objects.select_related("dataset", "result").all()

    def perform_create(self, serializer):
        job = serializer.save(created_by=self.request.user)
        run_eda_computation(job)
        record_audit_event(
            request=self.request,
            action="RUN_EDA_JOB",
            resource_type="AnalysisJob",
            resource_id=str(job.id),
            details={"dataset": job.dataset.name, "job_type": job.job_type},
        )

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        """Download computed descriptive statistics as CSV."""
        job = self.get_object()
        if not hasattr(job, "result"):
            return Response(
                {"error": {"code": "no_result", "message": "EDA result not available yet."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="eda_{job.dataset.name}.csv"'
        writer = csv.writer(response)
        writer.writerow(
            ["Column", "Count", "Mean", "Median", "Mode", "Std", "Variance", "Min", "Max", "P25", "P75", "P95", "Missing %", "Outliers"]
        )
        res = job.result
        for col, stats in res.summary_stats.items():
            miss_pct = res.missing_values.get(col, {}).get("percentage", 0)
            out_cnt = res.outliers.get(col, {}).get("count", 0)
            writer.writerow(
                [
                    col,
                    stats.get("count"),
                    stats.get("mean"),
                    stats.get("median"),
                    stats.get("mode"),
                    stats.get("std"),
                    stats.get("variance"),
                    stats.get("min"),
                    stats.get("max"),
                    stats.get("p25"),
                    stats.get("p75"),
                    stats.get("p95"),
                    miss_pct,
                    out_cnt,
                ]
            )
        return response


class DatasetCompareView(APIView):
    """Compare two uploaded datasets across shared numeric clinical indicators."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not user_has_role(
            request.user,
            ROLE_SUPER_ADMIN,
            ROLE_HOSPITAL_ADMIN,
            ROLE_DOCTOR,
            ROLE_DATA_ANALYST,
        ):
            return Response(
                {"error": {"code": "forbidden", "message": "Not authorized."}},
                status=status.HTTP_403_FORBIDDEN,
            )
        ds1_id = request.data.get("dataset_1_id")
        ds2_id = request.data.get("dataset_2_id")
        ds1 = UploadedDataset.objects.filter(id=ds1_id).first()
        ds2 = UploadedDataset.objects.filter(id=ds2_id).first()
        if not ds1 or not ds2:
            return Response(
                {"error": {"code": "not_found", "message": "Both datasets must exist."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(compare_datasets_summary(ds1, ds2))
