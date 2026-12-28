"""Unit tests for LOINC laboratory reference range evaluator."""
from apps.clinical_records.engines.reference_ranges import evaluate_lab_value


def test_evaluate_lab_value_flags_normal_abnormal_and_critical():
    norm = evaluate_lab_value("FBG", 88.0, "MALE")
    assert norm["flag"] == "NORMAL"
    assert norm["is_abnormal"] is False

    high = evaluate_lab_value("CREAT", 1.8, "FEMALE")
    assert high["flag"] == "HIGH"
    assert high["is_abnormal"] is True

    crit = evaluate_lab_value("K", 6.8, "MALE")
    assert crit["flag"] == "CRITICAL_HIGH"
    assert crit["is_critical"] is True
