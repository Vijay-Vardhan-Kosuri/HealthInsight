"""Unit tests for RBAC helper functions."""
import pytest
from common.permissions import (
    ROLE_DOCTOR,
    ROLE_PATIENT,
    user_has_permission,
    user_has_role,
)


@pytest.mark.django_db
def test_user_has_role_and_permission_helpers(doctor_user, patient_user):
    assert user_has_role(doctor_user, ROLE_DOCTOR)
    assert not user_has_role(doctor_user, ROLE_PATIENT)
    assert user_has_permission(doctor_user, "predictions.request")
    assert not user_has_permission(patient_user, "predictions.request")
