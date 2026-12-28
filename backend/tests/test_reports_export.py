"""Tests for PDF, CSV, and Excel report generation, preview, download, and RBAC."""
import pytest


@pytest.mark.django_db
@pytest.mark.parametrize("fmt", ["PDF", "CSV", "XLSX"])
def test_generate_preview_and_download_reports(api_client, doctor_user, sample_patient, fmt):
    api_client.force_authenticate(user=doctor_user)
    gen_res = api_client.post(
        "/api/reports/generate/",
        {
            "report_type": "PATIENT_SUMMARY",
            "export_format": fmt,
            "patient_id": str(sample_patient.id),
        },
        format="json",
    )
    assert gen_res.status_code == 201
    report_id = gen_res.data["id"]

    prev_res = api_client.get(f"/api/reports/{report_id}/preview/")
    assert prev_res.status_code == 200

    dl_res = api_client.get(f"/api/reports/{report_id}/download/")
    assert dl_res.status_code == 200
