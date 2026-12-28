"""Integration tests for EDA dataset comparison endpoint."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_compare_two_uploaded_datasets(api_client, analyst_user):
    api_client.force_authenticate(user=analyst_user)
    f1 = SimpleUploadedFile("d1.csv", b"age,bmi\n40,25.0\n50,28.0\n", content_type="text/csv")
    f2 = SimpleUploadedFile("d2.csv", b"age,bmi\n60,30.0\n70,32.0\n", content_type="text/csv")
    r1 = api_client.post("/api/datasets/", {"name": "D1", "file": f1}, format="multipart")
    r2 = api_client.post("/api/datasets/", {"name": "D2", "file": f2}, format="multipart")
    assert r1.status_code == 201 and r2.status_code == 201

    cmp_res = api_client.post(
        "/api/eda/compare-datasets/",
        {"dataset_1_id": r1.data["id"], "dataset_2_id": r2.data["id"]},
        format="json",
    )
    assert cmp_res.status_code == 200
    assert "age" in cmp_res.data["shared_numeric_columns"]
