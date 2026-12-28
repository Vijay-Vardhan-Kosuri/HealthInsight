"""Integration tests for profile update and password change endpoints."""
import pytest


@pytest.mark.django_db
def test_user_can_update_profile_and_change_password(api_client, doctor_user):
    api_client.force_authenticate(user=doctor_user)
    prof_res = api_client.patch(
        "/api/auth/me/",
        {"job_title": "Senior Cardiologist", "phone": "+91-9876543211"},
        format="json",
    )
    assert prof_res.status_code == 200
    assert prof_res.data["job_title"] == "Senior Cardiologist"

    pw_res = api_client.post(
        "/api/auth/change-password/",
        {
            "current_password": "TestPassword@2026",
            "new_password": "UpdatedPassword@2026",
            "confirm_password": "UpdatedPassword@2026",
        },
        format="json",
    )
    assert pw_res.status_code == 200
    doctor_user.refresh_from_db()
    assert doctor_user.check_password("UpdatedPassword@2026")
