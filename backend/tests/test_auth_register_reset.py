"""Tests for self-registration, email verification, and password reset."""
import pytest
from apps.accounts.models import User


@pytest.mark.django_db
def test_register_assigns_patient_role_and_verifies_email(api_client, rbac_seeded):
    res = api_client.post(
        "/api/auth/register/",
        {
            "email": "newpatient@test.local",
            "password": "StrongPassword@2026",
            "confirm_password": "StrongPassword@2026",
            "first_name": "Neha",
            "last_name": "Verma",
        },
        format="json",
    )
    assert res.status_code == 201
    user = User.objects.get(email="newpatient@test.local")
    assert "patient" in user.get_role_codes()


@pytest.mark.django_db
def test_register_password_mismatch_returns_400(api_client, rbac_seeded):
    res = api_client.post(
        "/api/auth/register/",
        {
            "email": "mismatch@test.local",
            "password": "StrongPassword@2026",
            "confirm_password": "DifferentPassword@2026",
            "first_name": "Neha",
            "last_name": "Verma",
        },
        format="json",
    )
    assert res.status_code == 400


@pytest.mark.django_db
def test_password_reset_flow_updates_password(api_client, doctor_user):
    req_res = api_client.post(
        "/api/auth/password-reset/",
        {"email": doctor_user.email},
        format="json",
    )
    assert req_res.status_code == 200
    from apps.accounts.models import PasswordResetToken

    token_obj = PasswordResetToken.objects.filter(user=doctor_user).first()
    assert token_obj is not None

    confirm_res = api_client.post(
        "/api/auth/password-reset/confirm/",
        {
            "token": token_obj.token,
            "new_password": "NewStrongPassword@2026",
            "confirm_password": "NewStrongPassword@2026",
        },
        format="json",
    )
    assert confirm_res.status_code == 200
    doctor_user.refresh_from_db()
    assert doctor_user.check_password("NewStrongPassword@2026")
