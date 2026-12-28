"""Cohort stratification and clinical quality indicator calculators."""
from typing import Any

from apps.clinical_records.models import ClinicalObservation, LaboratoryResult, PatientMedication


def compute_cohort_stratification(patients_qs: Any) -> dict[str, Any]:
    """Compute hypertension control, glycemic control, polypharmacy, and abnormal lab rates."""
    total = patients_qs.count()
    patient_ids = list(patients_qs.values_list("id", flat=True))
    if total == 0:
        return {
            "total_cohort": 0,
            "bp_control_rate_pct": 0.0,
            "glycemic_control_rate_pct": 0.0,
            "polypharmacy_rate_pct": 0.0,
            "abnormal_lab_rate_pct": 0.0,
        }

    controlled_bp = patients_qs.filter(systolic_bp__lt=140, diastolic_bp__lt=90).count()
    bp_measured = patients_qs.filter(systolic_bp__isnull=False, diastolic_bp__isnull=False).count()
    bp_control_rate = round((controlled_bp / bp_measured) * 100, 1) if bp_measured else 0.0

    obs_hba1c = ClinicalObservation.objects.filter(
        patient_id__in=patient_ids, hba1c_percent__isnull=False
    )
    hba1c_total = obs_hba1c.count()
    hba1c_controlled = obs_hba1c.filter(hba1c_percent__lt=7.0).count()
    glycemic_control_rate = round((hba1c_controlled / hba1c_total) * 100, 1) if hba1c_total else 0.0

    polypharmacy_count = 0
    for pid in patient_ids:
        active_meds = PatientMedication.objects.filter(patient_id=pid, is_active=True).count()
        if active_meds >= 5:
            polypharmacy_count += 1
    polypharmacy_rate = round((polypharmacy_count / total) * 100, 1)

    labs = LaboratoryResult.objects.filter(patient_id__in=patient_ids)
    labs_total = labs.count()
    labs_abn = labs.filter(is_abnormal=True).count()
    abnormal_lab_rate = round((labs_abn / labs_total) * 100, 1) if labs_total else 0.0

    return {
        "total_cohort": total,
        "bp_control_rate_pct": bp_control_rate,
        "glycemic_control_rate_pct": glycemic_control_rate,
        "polypharmacy_rate_pct": polypharmacy_rate,
        "abnormal_lab_rate_pct": abnormal_lab_rate,
    }
