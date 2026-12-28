"""Integration tests verifying prediction execution automatically creates RiskMonitoringRecord."""
import pytest
from apps.risk_monitoring.models import RiskMonitoringRecord


@pytest.mark.django_db
def test_prediction_creates_risk_monitoring_record(api_client, doctor_user, sample_patient):
    api_client.force_authenticate(user=doctor_user)
    res = api_client.post(
        "/api/predictions/run/",
        {
            "patient_id": str(sample_patient.id),
            "disease_type": "CARDIOVASCULAR",
            "features": {
                "age": 60,
                "bmi": 30.0,
                "systolic_bp": 155,
                "diastolic_bp": 95,
                "cholesterol_mg_dl": 250,
                "heart_rate": 84,
                "glucose_mg_dl": 130,
                "sex": "MALE",
                "smoking": "YES",
            },
        },
        format="json",
    )
    assert res.status_code == 201
    assert RiskMonitoringRecord.objects.filter(
        patient=sample_patient, disease_type="CARDIOVASCULAR"
    ).exists()
