"""Integration tests for LoginHistory listing endpoint."""
import pytest


@pytest.mark.django_db
def test_login_history_lists_user_attempts(api_client, doctor_user):
    api_client.post(
        "/api/auth/login/",
        {"email": doctor_user.email, "password": "TestPassword@2026"},
        format="json",
    )
    api_client.force_authenticate(user=doctor_user)
    res = api_client.get("/api/auth/login-history/")
    assert res.status_code == 200
    assert res.data["count"] >= 1
