"""Integration tests for Patient directory filtering and pagination."""
from datetime import date

import pytest
from apps.patients.models import Patient


@pytest.mark.django_db
def test_patient_filtering_by_sex_and_pagination(api_client, doctor_user, org_metro):
    for i in range(5):
        Patient.objects.create(
            organization=org_metro,
            first_name=f"Pat{i}",
            last_name="Test",
            date_of_birth=date(1985, 1, 1),
            sex="FEMALE" if i % 2 == 0 else "MALE",
        )
    api_client.force_authenticate(user=doctor_user)
    res = api_client.get("/api/patients/?sex=FEMALE&page_size=2")
    assert res.status_code == 200
    assert res.data["count"] == 3
    assert len(res.data["results"]) == 2
