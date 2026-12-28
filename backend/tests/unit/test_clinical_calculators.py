"""Unit tests for clinical calculators (eGFR, BP staging, MAP, BSA, HOMA-IR, CCI, FINDRISC)."""
from apps.clinical_records.engines.calculators import (
    calculate_bsa_mosteller,
    calculate_charlson_comorbidity_index,
    calculate_egfr_ckd_epi_2021,
    calculate_findrisc_score,
    calculate_homa_ir,
    calculate_mean_arterial_pressure,
    classify_blood_pressure,
)


def test_egfr_and_bp_and_clinical_scores():
    egfr_res = calculate_egfr_ckd_epi_2021(creatinine_mg_dl=1.0, age=45, sex="FEMALE")
    assert egfr_res["egfr"] > 60
    assert "G" in egfr_res["ckd_stage"]

    assert classify_blood_pressure(145, 92)["category"] == "STAGE_2"
    assert classify_blood_pressure(116, 74)["category"] == "NORMAL"
    assert calculate_mean_arterial_pressure(120, 80) == 93.3
    assert calculate_bsa_mosteller(170, 70) > 1.7
    assert calculate_homa_ir(100, 10)["homa_ir"] == 2.47

    cci = calculate_charlson_comorbidity_index(65, ["E11.9", "N18.3"])
    assert cci["cci_score"] == 5

    findrisc = calculate_findrisc_score(
        age=58, bmi=31.0, waist_cm=104, daily_activity=False, daily_vegetables=False,
        bp_medication=True, high_glucose_history=True, family_diabetes_history="FIRST_DEGREE"
    )
    assert findrisc["risk_tier"] in ("HIGH", "VERY_HIGH")
