"""Report builder generating PDF (ReportLab), CSV, and Excel (OpenPyXL) files."""
import csv
import io
from typing import Any

from django.core.files.base import ContentFile
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from apps.analytics.services import compute_dashboard_analytics
from apps.clinical_records.models import (
    Allergy,
    PatientCondition,
    PatientMedication,
    PatientVisit,
)
from apps.eda.models import AnalysisJob
from apps.ml_models.models import ModelVersion
from apps.patients.models import Patient
from apps.risk_monitoring.models import RiskMonitoringRecord

from .models import Report


def _build_report_rows(
    report_type: str, user: Any, patient_id: str | None = None
) -> tuple[str, list[str], list[list[Any]], dict[str, Any]]:
    """Collect structured rows and summary metadata for a given report type."""
    rows: list[list[Any]] = []
    if report_type == Report.ReportType.PATIENT_SUMMARY and patient_id:
        patient = Patient.objects.filter(id=patient_id).first()
        if not patient:
            raise ValueError("Patient not found for patient summary report.")
        title = f"Patient Summary - {patient.full_name} ({patient.patient_code})"
        headers = ["Field", "Value"]
        rows = [
            ["Patient Code", patient.patient_code],
            ["Full Name", patient.full_name],
            ["Age / Sex", f"{patient.age} / {patient.sex}"],
            ["Blood Group", patient.blood_group],
            ["BMI", patient.bmi or "N/A"],
            ["Blood Pressure", patient.blood_pressure or "N/A"],
            ["Heart Rate", patient.heart_rate or "N/A"],
            ["Status", patient.status],
            ["Active Conditions", PatientCondition.objects.filter(patient=patient).count()],
            ["Recorded Allergies", Allergy.objects.filter(patient=patient).count()],
            ["Active Medications", PatientMedication.objects.filter(patient=patient, is_active=True).count()],
            ["Total Visits", PatientVisit.objects.filter(patient=patient).count()],
        ]
        return title, headers, rows, {"patient_code": patient.patient_code, "rows": rows}

    if report_type == Report.ReportType.ML_EVALUATION:
        title = "ML Model Evaluation Report"
        headers = ["Disease", "Algorithm", "Version", "Accuracy", "Precision", "Recall", "F1", "ROC-AUC", "Production"]
        rows = []
        for mv in ModelVersion.objects.select_related("ml_model", "metrics").all()[:30]:
            m = getattr(mv, "metrics", None)
            rows.append(
                [
                    mv.ml_model.disease_type,
                    mv.ml_model.algorithm,
                    mv.version,
                    m.accuracy if m else "",
                    m.precision if m else "",
                    m.recall if m else "",
                    m.f1_score if m else "",
                    m.roc_auc if m else "",
                    "Yes" if mv.is_production else "No",
                ]
            )
        return title, headers, rows, {"model_count": len(rows), "rows": rows[:15]}

    if report_type == Report.ReportType.DATA_QUALITY:
        title = "Dataset Data Quality Report"
        headers = ["Dataset", "Status", "Quality Score (%)", "Duplicates", "Completed At"]
        rows = []
        for job in AnalysisJob.objects.select_related("dataset", "result").filter(
            status=AnalysisJob.JobStatus.COMPLETED
        )[:30]:
            res = getattr(job, "result", None)
            rows.append(
                [
                    job.dataset.name,
                    job.status,
                    res.data_quality_score if res else "",
                    res.duplicate_count if res else "",
                    job.completed_at.isoformat() if job.completed_at else "",
                ]
            )
        return title, headers, rows, {"jobs_count": len(rows), "rows": rows[:15]}

    if report_type == Report.ReportType.RISK_DISTRIBUTION:
        title = "Patient Risk Segmentation Distribution Report"
        headers = ["Patient Code", "Patient Name", "Disease", "Risk Level", "Score", "Needs Review"]
        rows = []
        for rec in RiskMonitoringRecord.objects.select_related("patient").all()[:100]:
            rows.append(
                [
                    rec.patient.patient_code,
                    rec.patient.full_name,
                    rec.disease_type,
                    rec.risk_level,
                    rec.risk_score,
                    "Yes" if rec.requires_review else "No",
                ]
            )
        return title, headers, rows, {"record_count": len(rows), "rows": rows[:15]}

    # Default: Healthcare Analytics / Disease Prevalence / Monthly Performance
    analytics = compute_dashboard_analytics(user)
    title = f"{report_type.replace('_', ' ').title()}"
    headers = ["Section", "Metric", "Value"]
    rows = []
    for k, v in analytics["kpis"].items():
        rows.append(["KPI", k.replace("_", " ").title(), v])
    for d in analytics["disease_prevalence"]:
        rows.append(["Disease Prevalence", d["condition"], f"{d['count']} ({d['prevalence_pct']}%)"])
    for a in analytics["age_distribution"]:
        rows.append(["Age Distribution", a["bucket"], a["count"]])
    return title, headers, rows, {"kpis": analytics["kpis"], "rows": rows[:20]}


def generate_report_artifact(
    *,
    user: Any,
    report_type: str,
    export_format: str = "PDF",
    title: str | None = None,
    patient_id: str | None = None,
) -> Report:
    """Create a Report record and write its PDF, CSV, or XLSX artifact."""
    auto_title, headers, rows, summary = _build_report_rows(report_type, user, patient_id)
    final_title = title or auto_title

    report = Report.objects.create(
        organization=getattr(user, "organization", None),
        generated_by=user,
        patient_id=patient_id if patient_id else None,
        title=final_title,
        report_type=report_type,
        export_format=export_format,
        summary_payload={"headers": headers, **summary},
    )

    safe_slug = report_type.lower()
    if export_format == Report.ExportFormat.CSV:
        csv_buf = io.StringIO()
        writer = csv.writer(csv_buf)
        writer.writerow(headers)
        writer.writerows(rows)
        report.file.save(f"{safe_slug}_{report.id}.csv", ContentFile(csv_buf.getvalue().encode("utf-8")))
    elif export_format == Report.ExportFormat.XLSX:
        wb = Workbook()
        ws = wb.active
        ws.title = "Report"
        ws.append(headers)
        for r in rows:
            ws.append([str(c) if c is not None else "" for c in r])
        xlsx_buf = io.BytesIO()
        wb.save(xlsx_buf)
        report.file.save(f"{safe_slug}_{report.id}.xlsx", ContentFile(xlsx_buf.getvalue()))
    else:
        pdf_buf = io.BytesIO()
        p = canvas.Canvas(pdf_buf, pagesize=A4)
        width, height = A4
        y = height - 50
        p.setFont("Helvetica-Bold", 14)
        p.drawString(40, y, f"HealthInsight - {final_title}")
        y -= 20
        p.setFont("Helvetica", 9)
        p.drawString(40, y, f"Report Type: {report_type} | Generated By: {getattr(user, 'email', 'System')}")
        y -= 24
        p.setFont("Helvetica-Bold", 9)
        p.drawString(40, y, " | ".join(str(h) for h in headers))
        y -= 16
        p.setFont("Helvetica", 8)
        for r in rows[:45]:
            if y < 50:
                p.showPage()
                y = height - 50
                p.setFont("Helvetica", 8)
            line = " | ".join(str(c) for c in r)[:110]
            p.drawString(40, y, line)
            y -= 14
        p.save()
        report.file.save(f"{safe_slug}_{report.id}.pdf", ContentFile(pdf_buf.getvalue()))

    return report
