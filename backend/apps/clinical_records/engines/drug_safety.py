"""Drug-drug interaction and drug-allergy cross-reactivity screening engine."""
from typing import Any

DRUG_INTERACTIONS: list[dict[str, str]] = [
    {
        "drug_a": "lisinopril",
        "drug_b": "spironolactone",
        "severity": "HIGH",
        "mechanism": "Additive risk of hyperkalemia when combining ACE inhibitors with potassium-sparing diuretics.",
    },
    {
        "drug_a": "atorvastatin",
        "drug_b": "gemfibrozil",
        "severity": "HIGH",
        "mechanism": "Increased risk of myopathy and rhabdomyolysis.",
    },
    {
        "drug_a": "warfarin",
        "drug_b": "aspirin",
        "severity": "HIGH",
        "mechanism": "Elevated risk of gastrointestinal and systemic bleeding.",
    },
    {
        "drug_a": "metformin",
        "drug_b": "iodinated contrast",
        "severity": "MODERATE",
        "mechanism": "Risk of lactic acidosis in patients with impaired renal clearance.",
    },
    {
        "drug_a": "amlodipine",
        "drug_b": "simvastatin",
        "severity": "MODERATE",
        "mechanism": "Amlodipine increases simvastatin exposure; limit simvastatin dose.",
    },
]

ALLERGY_CROSS_REACTIVITY: dict[str, list[str]] = {
    "penicillin": ["amoxicillin", "ampicillin", "piperacillin"],
    "sulfa": ["sulfamethoxazole", "furosemide", "hydrochlorothiazide"],
    "aspirin": ["ibuprofen", "naproxen", "diclofenac", "ketorolac"],
}


def check_medication_safety(
    active_medications: list[str],
    allergies: list[str],
) -> dict[str, Any]:
    """Screen a patient's medication and allergy lists for known clinical conflicts."""
    normalized_meds = [m.strip().lower() for m in active_medications if m.strip()]
    normalized_allergies = [a.strip().lower() for a in allergies if a.strip()]

    interactions_found = []
    for rule in DRUG_INTERACTIONS:
        has_a = any(rule["drug_a"] in m for m in normalized_meds)
        has_b = any(rule["drug_b"] in m for m in normalized_meds)
        if has_a and has_b:
            interactions_found.append(rule)

    allergy_alerts = []
    for allergen in normalized_allergies:
        for med in normalized_meds:
            if allergen in med:
                allergy_alerts.append(
                    {
                        "allergen": allergen,
                        "medication": med,
                        "severity": "CRITICAL",
                        "reason": "Direct allergen match in active medication.",
                    }
                )
            for key, related in ALLERGY_CROSS_REACTIVITY.items():
                if key in allergen and any(r in med for r in related):
                    allergy_alerts.append(
                        {
                            "allergen": allergen,
                            "medication": med,
                            "severity": "HIGH",
                            "reason": f"Potential cross-reactivity within {key} class.",
                        }
                    )

    return {
        "interaction_count": len(interactions_found),
        "allergy_alert_count": len(allergy_alerts),
        "interactions": interactions_found,
        "allergy_alerts": allergy_alerts,
    }
