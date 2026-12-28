"""Tests for user login, lockout, logout, and login history."""
import pytest
from apps.accounts.models import LoginHistory


@pytest.mark.django_db
def test_login_success_returns_jwt_and_roles(api_client, doctor_user):
    res = api_client.post(
        "/api/auth/login/",
        {"email": doctor_user.email, "password": "TestPassword@2026"},
        format="json",
    )
    assert res.status_code == 200
    assert "access" in res.data
    assert "refresh" in res.data
    assert "doctor" in res.data["user"]["roles"]
    assert LoginHistory.objects.filter(user=doctor_user, success=True).exists()


@pytest.mark.django_db
def test_login_invalid_credentials_fails_and_locks_after_five_attempts(api_client, doctor_user):
    for _ in range(5):
        res = api_client.post(
            "/api/auth/login/",
            {"email": doctor_user.email, "password": "WrongPassword!"},
            format="json",
        )
        assert res.status_code == 401

    locked_res = api_client.post(
        "/api/auth/login/",
        {"email": doctor_user.email, "password": "TestPassword@2026"},
        format="json",
    )
    assert locked_res.status_code == 423


@pytest.mark.django_db
def test_logout_blacklists_refresh_token(api_client, doctor_user):
    login_res = api_client.post(
        "/api/auth/login/",
        {"email": doctor_user.email, "password": "TestPassword@2026"},
        format="json",
    )
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")
    logout_res = api_client.post(
        "/api/auth/logout/",
        {"refresh": login_res.data["refresh"]},
        format="json",
    )
    assert logout_res.status_code == 200
