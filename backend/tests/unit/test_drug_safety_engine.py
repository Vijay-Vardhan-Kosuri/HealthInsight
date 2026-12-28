"""Unit tests for drug-drug interaction and allergy cross-reactivity screening."""
from apps.clinical_records.engines.drug_safety import check_medication_safety


def test_check_medication_safety_detects_interactions_and_allergies():
    report = check_medication_safety(
        active_medications=["Lisinopril 10mg", "Spironolactone 25mg", "Amoxicillin 500mg"],
        allergies=["Penicillin"],
    )
    assert report["interaction_count"] == 1
    assert report["allergy_alert_count"] == 1
