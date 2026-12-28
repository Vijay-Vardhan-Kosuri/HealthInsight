"""Security tests for dataset file upload extension and PII validation."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_non_csv_dataset_upload_is_rejected(api_client, analyst_user):
    api_client.force_authenticate(user=analyst_user)
    bad_file = SimpleUploadedFile("malicious.exe", b"MZ...", content_type="application/octet-stream")
    res = api_client.post(
        "/api/datasets/",
        {"name": "Bad Upload", "file": bad_file},
        format="multipart",
    )
    assert res.status_code == 400
