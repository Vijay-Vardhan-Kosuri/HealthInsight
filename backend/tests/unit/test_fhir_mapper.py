"""Unit tests for HL7 FHIR R4 Bundle serialization."""
import pytest
from apps.patients.fhir_mapper import patient_to_fhir_bundle


@pytest.mark.django_db
def test_patient_to_fhir_bundle_returns_valid_structure(sample_patient):
    bundle = patient_to_fhir_bundle(sample_patient)
    assert bundle["resourceType"] == "Bundle"
    assert bundle["type"] == "collection"
    assert bundle["total"] >= 1
    assert bundle["entry"][0]["resource"]["resourceType"] == "Patient"
