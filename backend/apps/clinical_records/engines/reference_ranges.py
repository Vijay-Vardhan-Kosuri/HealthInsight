"""LOINC-indexed laboratory reference ranges and automated abnormality evaluator."""
from typing import Any

LAB_REFERENCE_RANGES: dict[str, dict[str, Any]] = {
    "FBG": {
        "name": "Fasting Blood Glucose",
        "loinc": "1558-6",
        "unit": "mg/dL",
        "default": (70.0, 99.0),
        "critical_low": 45.0,
        "critical_high": 400.0,
    },
    "HBA1C": {
        "name": "Hemoglobin A1c",
        "loinc": "4548-4",
        "unit": "%",
        "default": (4.0, 5.6),
        "critical_low": None,
        "critical_high": 12.0,
    },
    "CREAT": {
        "name": "Serum Creatinine",
        "loinc": "2160-0",
        "unit": "mg/dL",
        "MALE": (0.74, 1.35),
        "FEMALE": (0.59, 1.04),
        "default": (0.60, 1.30),
        "critical_low": None,
        "critical_high": 5.0,
    },
    "TC": {
        "name": "Total Cholesterol",
        "loinc": "2093-3",
        "unit": "mg/dL",
        "default": (125.0, 200.0),
        "critical_low": None,
        "critical_high": 350.0,
    },
    "LDL": {
        "name": "LDL Cholesterol",
        "loinc": "2089-1",
        "unit": "mg/dL",
        "default": (0.0, 100.0),
        "critical_low": None,
        "critical_high": 250.0,
    },
    "HDL": {
        "name": "HDL Cholesterol",
        "loinc": "2085-9",
        "unit": "mg/dL",
        "MALE": (40.0, 100.0),
        "FEMALE": (50.0, 100.0),
        "default": (40.0, 100.0),
        "critical_low": 20.0,
        "critical_high": None,
    },
    "TRIG": {
        "name": "Triglycerides",
        "loinc": "2571-8",
        "unit": "mg/dL",
        "default": (0.0, 150.0),
        "critical_low": None,
        "critical_high": 500.0,
    },
    "HGB": {
        "name": "Hemoglobin",
        "loinc": "718-7",
        "unit": "g/dL",
        "MALE": (13.5, 17.5),
        "FEMALE": (12.0, 15.5),
        "default": (12.0, 17.5),
        "critical_low": 7.0,
        "critical_high": 20.0,
    },
    "NA": {
        "name": "Serum Sodium",
        "loinc": "2951-2",
        "unit": "mmol/L",
        "default": (136.0, 145.0),
        "critical_low": 120.0,
        "critical_high": 160.0,
    },
    "K": {
        "name": "Serum Potassium",
        "loinc": "2823-3",
        "unit": "mmol/L",
        "default": (3.5, 5.1),
        "critical_low": 2.5,
        "critical_high": 6.5,
    },
}


def evaluate_lab_value(
    test_code: str, value: float, sex: str = "MALE"
) -> dict[str, Any]:
    """Evaluate a numeric lab value against sex-specific reference and critical ranges."""
    code = test_code.upper()
    spec = LAB_REFERENCE_RANGES.get(code)
    if not spec:
        return {
            "known_test": False,
            "is_abnormal": False,
            "is_critical": False,
            "flag": "UNKNOWN",
        }

    low, high = spec.get(sex.upper(), spec["default"])
    crit_low = spec.get("critical_low")
    crit_high = spec.get("critical_high")

    is_critical = False
    if crit_low is not None and value <= crit_low:
        is_critical = True
        flag = "CRITICAL_LOW"
    elif crit_high is not None and value >= crit_high:
        is_critical = True
        flag = "CRITICAL_HIGH"
    elif value < low:
        flag = "LOW"
    elif value > high:
        flag = "HIGH"
    else:
        flag = "NORMAL"

    return {
        "known_test": True,
        "test_name": spec["name"],
        "loinc": spec["loinc"],
        "unit": spec["unit"],
        "reference_range": f"{low} - {high} {spec['unit']}",
        "is_abnormal": flag != "NORMAL",
        "is_critical": is_critical,
        "flag": flag,
    }
