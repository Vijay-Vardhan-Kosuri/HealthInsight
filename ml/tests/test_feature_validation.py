"""Tests for ML feature payload validation and physiological bounds."""
from ml.preprocessing.pipeline import validate_feature_payload


def test_validate_feature_payload_rejects_missing_and_invalid_values():
    ok, errs = validate_feature_payload("UNKNOWN_DISEASE", {})
    assert not ok
    assert "Unsupported disease" in errs[0]

    ok2, errs2 = validate_feature_payload(
        "DIABETES",
        {
            "age": 250,
            "bmi": 24.0,
            "glucose_mg_dl": 110,
            "hba1c_percent": 5.5,
            "systolic_bp": 120,
            "diastolic_bp": 80,
            "physical_activity_score": 5,
            "sex": "MALE",
        },
    )
    assert not ok2
    assert any("age" in e for e in errs2)
    assert any("family_history" in e for e in errs2)
