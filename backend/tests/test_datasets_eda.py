"""Tests for CSV dataset upload, validation, and Exploratory Data Analysis."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_upload_csv_and_run_eda_computes_stats_and_quality(api_client, analyst_user):
    api_client.force_authenticate(user=analyst_user)
    csv_bytes = (
        b"age,bmi,glucose,sex,target\n"
        b"45,26.5,110,MALE,0\n"
        b"58,31.2,165,FEMALE,1\n"
        b"58,31.2,165,FEMALE,1\n"
        b"39,,95,MALE,0\n"
    )
    upload = SimpleUploadedFile("cohort.csv", csv_bytes, content_type="text/csv")
    ds_res = api_client.post(
        "/api/datasets/",
        {"name": "Diabetes Sample", "file": upload},
        format="multipart",
    )
    assert ds_res.status_code == 201
    assert ds_res.data["is_validated"] is True
    assert ds_res.data["row_count"] == 4

    eda_res = api_client.post(
        "/api/eda/jobs/",
        {"dataset": ds_res.data["id"], "job_type": "FULL_EDA"},
        format="json",
    )
    assert eda_res.status_code == 201
    assert eda_res.data["status"] == "COMPLETED"
    assert eda_res.data["result"]["duplicate_count"] == 1
    assert eda_res.data["result"]["missing_values"]["bmi"]["count"] == 1

    dl_res = api_client.get(f"/api/eda/jobs/{eda_res.data['id']}/download/")
    assert dl_res.status_code == 200
