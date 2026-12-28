"""Unit tests for User lockout and failed login reset logic."""
import pytest


@pytest.mark.django_db
def test_user_lockout_and_reset(doctor_user):
    assert not doctor_user.is_locked
    for _ in range(5):
        doctor_user.record_failed_login(max_attempts=5, lock_minutes=15)
    assert doctor_user.is_locked
    doctor_user.reset_failed_logins("127.0.0.1")
    assert not doctor_user.is_locked
    assert doctor_user.failed_login_attempts == 0
    assert doctor_user.last_login_ip == "127.0.0.1"
