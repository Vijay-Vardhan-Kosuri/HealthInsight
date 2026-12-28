"""Unit tests for PasswordResetToken expiry and validity."""
import pytest
from apps.accounts.models import PasswordResetToken
from django.utils import timezone


@pytest.mark.django_db
def test_password_reset_token_validity_and_expiry(doctor_user):
    tok = PasswordResetToken.issue_for_user(doctor_user, ttl_minutes=30)
    assert tok.is_valid
    tok.used_at = timezone.now()
    tok.save()
    assert not tok.is_valid

    expired = PasswordResetToken.issue_for_user(doctor_user, ttl_minutes=-5)
    assert not expired.is_valid
