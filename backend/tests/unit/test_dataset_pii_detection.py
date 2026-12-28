"""Unit tests for dataset PII column detection."""
import pytest
from apps.datasets.models import UploadedDataset
from apps.datasets.services import validate_and_profile_dataset
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_dataset_validation_flags_direct_pii_columns(analyst_user):
    csv_file = SimpleUploadedFile("pii.csv", b"ssn,age,bmi\n123-45-6789,45,25.0\n", content_type="text/csv")
    ds = UploadedDataset.objects.create(name="PII Test", file=csv_file, uploaded_by=analyst_user)
    validate_and_profile_dataset(ds)
    assert ds.is_validated is False
    assert ds.status == UploadedDataset.ValidationStatus.INVALID
    assert any("ssn" in err.lower() for err in ds.validation_errors)
