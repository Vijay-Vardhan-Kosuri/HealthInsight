"""Analytics aggregation services computing real metrics from PostgreSQL/ORM records."""
from collections import Counter
from datetime import date, timedelta
from typing import Any

import numpy as np
from common.permissions import ROLE_SUPER_ADMIN, user_has_role
from django.db.models import Avg, Count
from django.db.models.functions import TruncMonth
from django.utils import timezone

from apps.clinical_records.models import ClinicalObservation, PatientCondition, PatientVisit
from apps.patients.models import Patient
from apps.predictions.models import PredictionRecord
from apps.risk_monitoring.models import RiskMonitoringRecord


def get_scoped_patients(
    user: Any,
    *,
    start_date: str | None = None,
    end_date: str | None = None,
    department_id: str | None = None,
    condition_id: str | None = None,
):
    """Return a filtered Patient queryset respecting organization isolation and query filters."""
    qs = Patient.objects.filter(is_archived=False)
    if not user_has_role(user, ROLE_SUPER_ADMIN):
        if user.organization_id:
            qs = qs.filter(organization_id=user.organization_id)
        else:
            return qs.none()

    if start_date:
        qs = qs.filter(created_at__date__gte=start_date)
    if end_date:
        qs = qs.filter(created_at__date__lte=end_date)
    if department_id:
        qs = qs.filter(department_id=department_id)
    if condition_id:
        qs = qs.filter(conditions__condition_id=condition_id).distinct()
    return qs


def compute_dashboard_analytics(
    user: Any,
    *,
    start_date: str | None = None,
    end_date: str | None = None,
    department_id: str | None = None,
    condition_id: str | None = None,
) -> dict[str, Any]:
    """Compute all KPIs, demographic distributions, clinical metrics, and trends."""
    patients = get_scoped_patients(
        user,
        start_date=start_date,
        end_date=end_date,
        department_id=department_id,
        condition_id=condition_id,
    )
    total_patients = patients.count()
    active_patients = patients.filter(status=Patient.PatientStatus.ACTIVE).count()
    thirty_days_ago = timezone.now() - timedelta(days=30)
    new_registrations = patients.filter(created_at__gte=thirty_days_ago).count()

    avg_bmi_val = patients.aggregate(avg_bmi=Avg("bmi"))["avg_bmi"]
    avg_bmi = round(float(avg_bmi_val), 2) if avg_bmi_val is not None else 0.0

    # Gender distribution
    gender_counts = (
        patients.values("sex")
        .annotate(count=Count("id"))
        .order_by("sex")
    )
    gender_distribution = [
        {"label": item["sex"], "count": item["count"]} for item in gender_counts
    ]

    # Age distribution buckets
    age_buckets = {"0-17": 0, "18-34": 0, "35-49": 0, "50-64": 0, "65+": 0}
    today = date.today()
    for dob in patients.values_list("date_of_birth", flat=True):
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        if age < 18:
            age_buckets["0-17"] += 1
        elif age < 35:
            age_buckets["18-34"] += 1
        elif age < 50:
            age_buckets["35-49"] += 1
        elif age < 65:
            age_buckets["50-64"] += 1
        else:
            age_buckets["65+"] += 1
    age_distribution = [{"bucket": k, "count": v} for k, v in age_buckets.items()]

    # Blood pressure distribution
    bp_buckets = {"Normal (<120/80)": 0, "Elevated (120-129/<80)": 0, "Stage 1 (130-139/80-89)": 0, "Stage 2 (>=140/90)": 0}
    for sys_bp, dia_bp in patients.values_list("systolic_bp", "diastolic_bp"):
        if sys_bp is None or dia_bp is None:
            continue
        if sys_bp >= 140 or dia_bp >= 90:
            bp_buckets["Stage 2 (>=140/90)"] += 1
        elif sys_bp >= 130 or dia_bp >= 80:
            bp_buckets["Stage 1 (130-139/80-89)"] += 1
        elif sys_bp >= 120 and dia_bp < 80:
            bp_buckets["Elevated (120-129/<80)"] += 1
        else:
            bp_buckets["Normal (<120/80)"] += 1
    bp_distribution = [{"category": k, "count": v} for k, v in bp_buckets.items()]

    # Common medical conditions & disease prevalence
    patient_ids = patients.values_list("id", flat=True)
    condition_counts = (
        PatientCondition.objects.filter(patient_id__in=patient_ids)
        .values("condition__name", "condition__icd10_code")
        .annotate(count=Count("id"))
        .order_by("-count")[:10]
    )
    disease_prevalence = [
        {
            "condition": item["condition__name"],
            "icd10_code": item["condition__icd10_code"],
            "count": item["count"],
            "prevalence_pct": round((item["count"] / total_patients) * 100, 1)
            if total_patients
            else 0.0,
        }
        for item in condition_counts
    ]

    diabetes_count = PatientCondition.objects.filter(
        patient_id__in=patient_ids, condition__name__icontains="diabetes"
    ).values("patient_id").distinct().count()
    diabetes_prevalence_pct = (
        round((diabetes_count / total_patients) * 100, 1) if total_patients else 0.0
    )

    # Monthly patient growth
    monthly_growth_qs = (
        patients.annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(registrations=Count("id"))
        .order_by("month")
    )
    monthly_patient_growth = [
        {
            "month": item["month"].strftime("%Y-%m") if item["month"] else "",
            "registrations": item["registrations"],
        }
        for item in monthly_growth_qs
    ]

    # Patient visit trends
    visit_trends_qs = (
        PatientVisit.objects.filter(patient_id__in=patient_ids)
        .annotate(month=TruncMonth("visit_date"))
        .values("month")
        .annotate(visits=Count("id"))
        .order_by("month")
    )
    visit_trends = [
        {
            "month": item["month"].strftime("%Y-%m") if item["month"] else "",
            "visits": item["visits"],
        }
        for item in visit_trends_qs
    ]

    # Cardiovascular & overall risk distribution from PredictionRecord & RiskMonitoringRecord
    preds = PredictionRecord.objects.filter(patient_id__in=patient_ids)
    cvd_counts = Counter(
        preds.filter(disease_type="CARDIOVASCULAR").values_list("risk_category", flat=True)
    )
    cardiovascular_risk_distribution = [
        {"risk_level": lvl, "count": cvd_counts.get(lvl, 0)}
        for lvl in ("LOW", "MODERATE", "HIGH", "CRITICAL")
    ]

    risk_segments = RiskMonitoringRecord.objects.filter(patient_id__in=patient_ids)
    high_risk_counts = Counter(risk_segments.values_list("risk_level", flat=True))
    high_risk_distribution = [
        {"risk_level": lvl, "count": high_risk_counts.get(lvl, 0)}
        for lvl in ("LOW", "MODERATE", "HIGH", "CRITICAL")
    ]
    high_risk_patients_count = (
        risk_segments.filter(risk_level__in=["HIGH", "CRITICAL"])
        .values("patient_id")
        .distinct()
        .count()
    )

    # Correlation matrix across numeric indicators (Age, BMI, Systolic BP, Diastolic BP, Heart Rate)
    numeric_rows = []
    for dob, bmi, sbp, dbp, hr in patients.values_list(
        "date_of_birth", "bmi", "systolic_bp", "diastolic_bp", "heart_rate"
    ):
        if bmi is not None and sbp is not None and dbp is not None and hr is not None:
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            numeric_rows.append([age, float(bmi), float(sbp), float(dbp), float(hr)])

    feature_names = ["Age", "BMI", "Systolic BP", "Diastolic BP", "Heart Rate"]
    correlation_matrix = []
    if len(numeric_rows) >= 3:
        arr = np.array(numeric_rows, dtype=float)
        with np.errstate(divide="ignore", invalid="ignore"):
            corr = np.corrcoef(arr, rowvar=False)
        corr = np.nan_to_num(corr, nan=0.0)
        for i, row_name in enumerate(feature_names):
            row_dict: dict[str, Any] = {"feature": row_name}
            for j, col_name in enumerate(feature_names):
                row_dict[col_name] = round(float(corr[i, j]), 3)
            correlation_matrix.append(row_dict)

    # Clinical indicator averages
    obs_agg = ClinicalObservation.objects.filter(patient_id__in=patient_ids).aggregate(
        avg_glucose=Avg("glucose_mg_dl"),
        avg_cholesterol=Avg("cholesterol_mg_dl"),
        avg_hba1c=Avg("hba1c_percent"),
        avg_spo2=Avg("spo2_percent"),
    )

    return {
        "kpis": {
            "total_patients": total_patients,
            "active_patients": active_patients,
            "new_registrations_30d": new_registrations,
            "average_bmi": avg_bmi,
            "diabetes_prevalence_pct": diabetes_prevalence_pct,
            "high_risk_patients": high_risk_patients_count,
        },
        "indicator_averages": {
            "glucose_mg_dl": round(float(obs_agg["avg_glucose"]), 1)
            if obs_agg["avg_glucose"]
            else None,
            "cholesterol_mg_dl": round(float(obs_agg["avg_cholesterol"]), 1)
            if obs_agg["avg_cholesterol"]
            else None,
            "hba1c_percent": round(float(obs_agg["avg_hba1c"]), 2)
            if obs_agg["avg_hba1c"]
            else None,
            "spo2_percent": round(float(obs_agg["avg_spo2"]), 1)
            if obs_agg["avg_spo2"]
            else None,
        },
        "gender_distribution": gender_distribution,
        "age_distribution": age_distribution,
        "blood_pressure_distribution": bp_distribution,
        "disease_prevalence": disease_prevalence,
        "monthly_patient_growth": monthly_patient_growth,
        "visit_trends": visit_trends,
        "cardiovascular_risk_distribution": cardiovascular_risk_distribution,
        "high_risk_distribution": high_risk_distribution,
        "correlation_matrix": correlation_matrix,
    }
