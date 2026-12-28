"""Tests for medical conditions, allergies, medications, observations, visits, and labs."""
import pytest
from apps.clinical_records.models import MedicalCondition, Medication


@pytest.mark.django_db
def test_doctor_can_record_clinical_observations_and_conditions(
    api_client, doctor_user, sample_patient
):
    cond = MedicalCondition.objects.create(
        icd10_code="E11", name="Type 2 Diabetes Mellitus", category="Endocrine"
    )
    med = Medication.objects.create(name="Metformin 500mg", generic_name="Metformin")
    api_client.force_authenticate(user=doctor_user)

    c_res = api_client.post(
        "/api/medical-history/conditions/",
        {"patient": str(sample_patient.id), "condition": str(cond.id), "severity": "MODERATE"},
        format="json",
    )
    assert c_res.status_code == 201

    m_res = api_client.post(
        "/api/medical-history/medications/",
        {
            "patient": str(sample_patient.id),
            "medication": str(med.id),
            "dosage": "500mg",
            "frequency": "Twice daily",
        },
        format="json",
    )
    assert m_res.status_code == 201

    o_res = api_client.post(
        "/api/clinical-observations/",
        {
            "patient": str(sample_patient.id),
            "systolic_bp": 130,
            "diastolic_bp": 84,
            "glucose_mg_dl": 142.0,
            "hba1c_percent": 6.7,
        },
        format="json",
    )
    assert o_res.status_code == 201
