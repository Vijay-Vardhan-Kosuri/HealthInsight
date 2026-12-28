"""Security tests ensuring deactivated users cannot log in."""
import pytest


@pytest.mark.django_db
def test_deactivated_user_cannot_login(api_client, doctor_user):
    doctor_user.is_active = False
    doctor_user.save(update_fields=["is_active"])
    res = api_client.post(
        "/api/auth/login/",
        {"email": doctor_user.email, "password": "TestPassword@2026"},
        format="json",
    )
    assert res.status_code == 403
