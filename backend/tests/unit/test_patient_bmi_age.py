"""Unit tests for Patient age, BMI, and blood pressure display properties."""
import pytest


@pytest.mark.django_db
def test_patient_computed_properties(sample_patient):
    assert sample_patient.full_name == "Aarav Sharma"
    assert sample_patient.age >= 35
    assert sample_patient.bmi == 25.47
    assert sample_patient.blood_pressure == "128/84"
