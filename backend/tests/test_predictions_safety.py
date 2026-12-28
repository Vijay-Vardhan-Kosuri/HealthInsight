"""Tests for ML prediction execution, validation, safety disclaimers, and clinician review."""
import pytest


@pytest.mark.django_db
def test_prediction_run_returns_risk_and_clinical_disclaimer(
    api_client, doctor_user, sample_patient, patient_user
):
    api_client.force_authenticate(user=doctor_user)
    res = api_client.post(
        "/api/predictions/run/",
        {
            "patient_id": str(sample_patient.id),
            "disease_type": "DIABETES",
            "features": {
                "age": 54,
                "bmi": 30.2,
                "glucose_mg_dl": 162,
                "hba1c_percent": 7.1,
                "systolic_bp": 140,
                "diastolic_bp": 88,
                "physical_activity_score": 3,
                "sex": "MALE",
                "family_history": "YES",
            },
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["risk_category"] in ("LOW", "MODERATE", "HIGH", "CRITICAL")
    assert "NOT a confirmed medical diagnosis" in res.data["disclaimer"]
    pred_id = res.data["id"]

    # Patient cannot see unapproved prediction
    api_client.force_authenticate(user=patient_user)
    assert api_client.get("/api/predictions/").data["count"] == 0

    # Doctor approves prediction for patient
    api_client.force_authenticate(user=doctor_user)
    rev_res = api_client.post(
        f"/api/predictions/{pred_id}/review/",
        {"approved_for_patient": True, "review_notes": "Follow up with HbA1c lab."},
        format="json",
    )
    assert rev_res.status_code == 200
    assert rev_res.data["approved_for_patient"] is True

    # Patient now sees approved prediction
    api_client.force_authenticate(user=patient_user)
    assert api_client.get("/api/predictions/").data["count"] == 1


@pytest.mark.django_db
def test_prediction_rejects_out_of_bounds_inputs(api_client, doctor_user):
    api_client.force_authenticate(user=doctor_user)
    res = api_client.post(
        "/api/predictions/run/",
        {
            "disease_type": "DIABETES",
            "features": {
                "age": 300,
                "bmi": 25.0,
                "glucose_mg_dl": 110,
                "hba1c_percent": 5.5,
                "systolic_bp": 120,
                "diastolic_bp": 80,
                "physical_activity_score": 5,
                "sex": "MALE",
                "family_history": "NO",
            },
        },
        format="json",
    )
    assert res.status_code == 400
