"""Integration tests for dataset preview and re-validation endpoints."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_dataset_preview_and_revalidate(api_client, analyst_user):
    api_client.force_authenticate(user=analyst_user)
    csv_file = SimpleUploadedFile("prev.csv", b"age,bmi\n30,22.0\n40,26.0\n", content_type="text/csv")
    create_res = api_client.post("/api/datasets/", {"name": "Prev DS", "file": csv_file}, format="multipart")
    ds_id = create_res.data["id"]

    prev_res = api_client.get(f"/api/datasets/{ds_id}/preview/")
    assert prev_res.status_code == 200
    assert len(prev_res.data["rows"]) == 2

    val_res = api_client.post(f"/api/datasets/{ds_id}/validate/")
    assert val_res.status_code == 200
    assert val_res.data["is_validated"] is True
