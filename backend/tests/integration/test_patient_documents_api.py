"""Integration tests for Patient clinical document upload and listing."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_doctor_can_upload_and_list_patient_documents(api_client, doctor_user, sample_patient):
    api_client.force_authenticate(user=doctor_user)
    doc = SimpleUploadedFile("ecg_report.pdf", b"%PDF-1.4 sample content", content_type="application/pdf")
    res = api_client.post(
        f"/api/patients/{sample_patient.id}/documents/",
        {"title": "Baseline ECG", "document_type": "ECG", "file": doc},
        format="multipart",
    )
    assert res.status_code == 201

    list_res = api_client.get(f"/api/patients/{sample_patient.id}/documents/")
    assert list_res.status_code == 200
    assert len(list_res.data) == 1
