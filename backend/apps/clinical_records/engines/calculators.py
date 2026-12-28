"""Evidence-based clinical risk and physiological calculators."""
import math
from typing import Any


def calculate_egfr_ckd_epi_2021(
    creatinine_mg_dl: float, age: int, sex: str
) -> dict[str, Any]:
    """Compute eGFR using the race-free CKD-EPI 2021 creatinine equation (mL/min/1.73m²)."""
    if creatinine_mg_dl <= 0 or age <= 0:
        raise ValueError("Creatinine and age must be positive values.")
    is_female = sex.upper() == "FEMALE"
    kappa = 0.7 if is_female else 0.9
    alpha = -0.241 if is_female else -0.302
    sex_factor = 1.012 if is_female else 1.0

    ratio = creatinine_mg_dl / kappa
    egfr = (
        142.0
        * (min(ratio, 1.0) ** alpha)
        * (max(ratio, 1.0) ** -1.200)
        * (0.9938 ** age)
        * sex_factor
    )
    egfr_rounded = round(egfr, 1)

    if egfr_rounded >= 90:
        stage = "G1 (Normal or high)"
    elif egfr_rounded >= 60:
        stage = "G2 (Mildly decreased)"
    elif egfr_rounded >= 45:
        stage = "G3a (Mildly to moderately decreased)"
    elif egfr_rounded >= 30:
        stage = "G3b (Moderately to severely decreased)"
    elif egfr_rounded >= 15:
        stage = "G4 (Severely decreased)"
    else:
        stage = "G5 (Kidney failure)"

    return {"egfr": egfr_rounded, "unit": "mL/min/1.73m2", "ckd_stage": stage}


def classify_blood_pressure(systolic_bp: int, diastolic_bp: int) -> dict[str, str]:
    """Classify blood pressure per ACC/AHA guidelines."""
    if systolic_bp > 180 or diastolic_bp > 120:
        return {"category": "HYPERTENSIVE_CRISIS", "label": "Hypertensive Crisis"}
    if systolic_bp >= 140 or diastolic_bp >= 90:
        return {"category": "STAGE_2", "label": "Stage 2 Hypertension"}
    if systolic_bp >= 130 or diastolic_bp >= 80:
        return {"category": "STAGE_1", "label": "Stage 1 Hypertension"}
    if 120 <= systolic_bp <= 129 and diastolic_bp < 80:
        return {"category": "ELEVATED", "label": "Elevated"}
    return {"category": "NORMAL", "label": "Normal"}


def calculate_mean_arterial_pressure(systolic_bp: int, diastolic_bp: int) -> float:
    """Compute Mean Arterial Pressure (MAP) in mmHg."""
    return round((systolic_bp + 2.0 * diastolic_bp) / 3.0, 1)


def calculate_pulse_pressure(systolic_bp: int, diastolic_bp: int) -> int:
    """Compute Pulse Pressure (SBP - DBP) in mmHg."""
    return int(systolic_bp - diastolic_bp)


def calculate_bsa_mosteller(height_cm: float, weight_kg: float) -> float:
    """Compute Body Surface Area (m²) using the Mosteller formula."""
    if height_cm <= 0 or weight_kg <= 0:
        raise ValueError("Height and weight must be positive.")
    return round(math.sqrt((height_cm * weight_kg) / 3600.0), 3)


def calculate_homa_ir(fasting_glucose_mg_dl: float, fasting_insulin_uiu_ml: float) -> dict[str, Any]:
    """Compute HOMA-IR insulin resistance index."""
    if fasting_glucose_mg_dl <= 0 or fasting_insulin_uiu_ml <= 0:
        raise ValueError("Glucose and insulin must be positive.")
    score = round((fasting_glucose_mg_dl * fasting_insulin_uiu_ml) / 405.0, 2)
    status = "Normal" if score < 1.9 else ("Early Insulin Resistance" if score < 2.9 else "Significant Insulin Resistance")
    return {"homa_ir": score, "interpretation": status}


def calculate_charlson_comorbidity_index(age: int, condition_codes: list[str]) -> dict[str, Any]:
    """Compute Charlson Comorbidity Index (CCI) and estimated 10-year survival."""
    weights = {
        "I21": 1, "I50": 1, "I73": 1, "I63": 1, "F03": 1,
        "J44": 1, "M05": 1, "K25": 1, "K70": 1, "E11": 1,
        "E10": 1, "G81": 2, "N18": 2, "C80": 2, "K74": 3, "B20": 6,
    }
    score = 0
    matched = []
    for code in set(condition_codes):
        prefix = code[:3].upper()
        if prefix in weights:
            score += weights[prefix]
            matched.append(prefix)

    # Age adjustment (+1 per decade >= 50)
    age_points = max(0, min(4, (age - 40) // 10)) if age >= 50 else 0
    total_score = score + age_points
    survival_10y = round(0.983 ** math.exp(total_score * 0.9) * 100.0, 1)
    return {
        "cci_score": total_score,
        "comorbidity_points": score,
        "age_points": age_points,
        "matched_prefixes": matched,
        "estimated_10y_survival_pct": max(0.0, min(100.0, survival_10y)),
    }


def calculate_findrisc_score(
    *,
    age: int,
    bmi: float,
    waist_cm: float,
    daily_activity: bool,
    daily_vegetables: bool,
    bp_medication: bool,
    high_glucose_history: bool,
    family_diabetes_history: str = "NONE",
) -> dict[str, Any]:
    """Compute Finnish Diabetes Risk Score (FINDRISC) screening estimate."""
    points = 0
    if 45 <= age <= 54:
        points += 2
    elif 55 <= age <= 64:
        points += 3
    elif age > 64:
        points += 4

    if 25 <= bmi <= 30:
        points += 1
    elif bmi > 30:
        points += 3

    if waist_cm >= 102:
        points += 4
    elif waist_cm >= 94:
        points += 3

    if not daily_activity:
        points += 2
    if not daily_vegetables:
        points += 1
    if bp_medication:
        points += 2
    if high_glucose_history:
        points += 5

    if family_diabetes_history == "FIRST_DEGREE":
        points += 5
    elif family_diabetes_history == "SECOND_DEGREE":
        points += 3

    if points < 7:
        tier = "LOW"
    elif points <= 11:
        tier = "SLIGHTLY_ELEVATED"
    elif points <= 14:
        tier = "MODERATE"
    elif points <= 20:
        tier = "HIGH"
    else:
        tier = "VERY_HIGH"

    return {"findrisc_score": points, "risk_tier": tier}
