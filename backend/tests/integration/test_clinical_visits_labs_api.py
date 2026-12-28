"""Integration tests for PatientVisit, Allergy, and LaboratoryResult APIs."""
import pytest


@pytest.mark.django_db
def test_doctor_records_visit_allergy_and_lab_result(api_client, doctor_user, sample_patient):
    api_client.force_authenticate(user=doctor_user)

    v_res = api_client.post(
        "/api/medical-history/visits/",
        {
            "patient": str(sample_patient.id),
            "visit_type": "OUTPATIENT",
            "chief_complaint": "Routine hypertension check",
            "diagnosis_summary": "Controlled on current regimen.",
        },
        format="json",
    )
    assert v_res.status_code == 201

    a_res = api_client.post(
        "/api/medical-history/allergies/",
        {
            "patient": str(sample_patient.id),
            "allergen": "Penicillin",
            "reaction": "Urticaria",
            "severity": "MODERATE",
        },
        format="json",
    )
    assert a_res.status_code == 201

    l_res = api_client.post(
        "/api/medical-history/labs/",
        {
            "patient": str(sample_patient.id),
            "test_name": "HbA1c",
            "test_code": "HBA1C",
            "value_numeric": 6.4,
            "unit": "%",
            "is_abnormal": True,
        },
        format="json",
    )
    assert l_res.status_code == 201
