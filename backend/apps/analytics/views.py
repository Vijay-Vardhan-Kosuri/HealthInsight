"""Views for Healthcare Analytics Dashboard and Patient self-service health indicators."""
import csv

from common.permissions import (
    ROLE_DATA_ANALYST,
    ROLE_DOCTOR,
    ROLE_HOSPITAL_ADMIN,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from django.http import HttpResponse
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import record_audit_event
from apps.patients.models import Patient

from .services import compute_dashboard_analytics


class DashboardAnalyticsView(APIView):
    """Return aggregated, de-identified healthcare analytics for authorized staff & analysts."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not user_has_role(
            request.user,
            ROLE_SUPER_ADMIN,
            ROLE_HOSPITAL_ADMIN,
            ROLE_DOCTOR,
            ROLE_DATA_ANALYST,
        ):
            return Response(
                {"error": {"code": "forbidden", "message": "Not authorized for population analytics."}},
                status=status.HTTP_403_FORBIDDEN,
            )

        data = compute_dashboard_analytics(
            request.user,
            start_date=request.query_params.get("start_date"),
            end_date=request.query_params.get("end_date"),
            department_id=request.query_params.get("department"),
            condition_id=request.query_params.get("condition"),
        )
        return Response(data)


class AnalyticsExportCSVView(APIView):
    """Export filtered de-identified analytics summary as CSV."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not user_has_role(
            request.user,
            ROLE_SUPER_ADMIN,
            ROLE_HOSPITAL_ADMIN,
            ROLE_DOCTOR,
            ROLE_DATA_ANALYST,
        ):
            return Response(
                {"error": {"code": "forbidden", "message": "Not authorized to export analytics."}},
                status=status.HTTP_403_FORBIDDEN,
            )

        data = compute_dashboard_analytics(
            request.user,
            start_date=request.query_params.get("start_date"),
            end_date=request.query_params.get("end_date"),
            department_id=request.query_params.get("department"),
            condition_id=request.query_params.get("condition"),
        )
        record_audit_event(
            request=request,
            action="EXPORT_ANALYTICS_CSV",
            resource_type="Analytics",
            details={"filters": dict(request.query_params)},
        )

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="healthinsight_analytics.csv"'
        writer = csv.writer(response)
        writer.writerow(["Section", "Metric", "Value"])
        for k, v in data["kpis"].items():
            writer.writerow(["KPI", k, v])
        for item in data["disease_prevalence"]:
            writer.writerow(["Disease Prevalence", item["condition"], f"{item['count']} ({item['prevalence_pct']}%)"])
        for item in data["age_distribution"]:
            writer.writerow(["Age Distribution", item["bucket"], item["count"]])
        for item in data["gender_distribution"]:
            writer.writerow(["Gender Distribution", item["label"], item["count"]])
        return response


class PatientPersonalHealthView(APIView):
    """Personal health indicators endpoint for logged-in Patients."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        patient = Patient.objects.filter(user=request.user).first()
        if not patient:
            return Response(
                {"patient": None, "observations": [], "approved_predictions": []}
            )
        observations = list(
            patient.observations.values(
                "id",
                "observed_at",
                "systolic_bp",
                "diastolic_bp",
                "heart_rate",
                "glucose_mg_dl",
                "cholesterol_mg_dl",
                "hba1c_percent",
            )[:20]
        )
        approved_predictions = list(
            patient.predictions.filter(approved_for_patient=True).values(
                "id",
                "disease_type",
                "risk_category",
                "probability",
                "disclaimer",
                "predicted_at",
            )[:10]
        )
        return Response(
            {
                "patient": {
                    "id": str(patient.id),
                    "patient_code": patient.patient_code,
                    "full_name": patient.full_name,
                    "age": patient.age,
                    "sex": patient.sex,
                    "blood_group": patient.blood_group,
                    "bmi": patient.bmi,
                    "blood_pressure": patient.blood_pressure,
                    "heart_rate": patient.heart_rate,
                    "status": patient.status,
                },
                "observations": observations,
                "approved_predictions": approved_predictions,
            }
        )
