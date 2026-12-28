"""Tests for TOTP Multi-Factor Authentication setup, login challenge, and disable."""
import pyotp
import pytest


@pytest.mark.django_db
def test_mfa_setup_verify_and_login_challenge(api_client, doctor_user):
    api_client.force_authenticate(user=doctor_user)
    setup_res = api_client.post("/api/auth/mfa/setup/")
    assert setup_res.status_code == 200
    secret = setup_res.data["secret"]

    otp = pyotp.TOTP(secret).now()
    verify_res = api_client.post("/api/auth/mfa/verify/", {"otp_code": otp}, format="json")
    assert verify_res.status_code == 200
    assert verify_res.data["mfa_enabled"] is True

    api_client.force_authenticate(user=None)
    challenge_res = api_client.post(
        "/api/auth/login/",
        {"email": doctor_user.email, "password": "TestPassword@2026"},
        format="json",
    )
    assert challenge_res.status_code == 200
    assert challenge_res.data["mfa_required"] is True

    login_res = api_client.post(
        "/api/auth/login/",
        {
            "email": doctor_user.email,
            "password": "TestPassword@2026",
            "otp_code": pyotp.TOTP(secret).now(),
        },
        format="json",
    )
    assert login_res.status_code == 200
    assert "access" in login_res.data
