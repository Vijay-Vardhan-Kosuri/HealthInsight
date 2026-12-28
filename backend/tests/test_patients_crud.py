"""Tests for Patient registration, BMI calculation, search, filtering, and archiving."""
import pytest


@pytest.mark.django_db
def test_doctor_can_register_patient_and_auto_calculate_bmi(api_client, doctor_user, org_metro):
    api_client.force_authenticate(user=doctor_user)
    res = api_client.post(
        "/api/patients/",
        {
            "organization": str(org_metro.id),
            "first_name": "Meera",
            "last_name": "Nair",
            "date_of_birth": "1990-04-12",
            "sex": "FEMALE",
            "blood_group": "B+",
            "height_cm": 165.0,
            "weight_kg": 60.0,
            "systolic_bp": 118,
            "diastolic_bp": 76,
            "heart_rate": 70,
            "contact": {"phone": "+91-9876543210", "city": "Delhi"},
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["patient_code"].startswith("PAT-")
    assert res.data["bmi"] == 22.04


@pytest.mark.django_db
def test_patient_search_and_archive_restore(api_client, hospital_admin_user, sample_patient):
    api_client.force_authenticate(user=hospital_admin_user)
    search_res = api_client.get("/api/patients/?search=Aarav")
    assert search_res.status_code == 200
    assert search_res.data["count"] == 1

    arch_res = api_client.post(f"/api/patients/{sample_patient.id}/archive/")
    assert arch_res.status_code == 200
    assert arch_res.data["is_archived"] is True

    rest_res = api_client.post(f"/api/patients/{sample_patient.id}/restore/")
    assert rest_res.status_code == 200
    assert rest_res.data["is_archived"] is False
