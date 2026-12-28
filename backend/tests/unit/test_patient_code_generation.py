"""Unit tests for sequential Patient ID generation."""
from datetime import date

import pytest
from apps.patients.models import Patient


@pytest.mark.django_db
def test_patient_code_auto_increments(org_metro):
    p1 = Patient.objects.create(
        organization=org_metro, first_name="A", last_name="One", date_of_birth=date(1990, 1, 1), sex="MALE"
    )
    p2 = Patient.objects.create(
        organization=org_metro, first_name="B", last_name="Two", date_of_birth=date(1991, 1, 1), sex="FEMALE"
    )
    assert p1.patient_code != p2.patient_code
    assert p1.patient_code.startswith("PAT-")
    assert p2.patient_code.startswith("PAT-")
