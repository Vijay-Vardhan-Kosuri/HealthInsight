"""Unit tests for cohort stratification quality indicators."""
import pytest
from apps.analytics.cohort_stratification import compute_cohort_stratification
from apps.patients.models import Patient


@pytest.mark.django_db
def test_cohort_stratification_computes_bp_control_rate(sample_patient):
    qs = Patient.objects.filter(id=sample_patient.id)
    stats = compute_cohort_stratification(qs)
    assert stats["total_cohort"] == 1
    assert stats["bp_control_rate_pct"] == 100.0
