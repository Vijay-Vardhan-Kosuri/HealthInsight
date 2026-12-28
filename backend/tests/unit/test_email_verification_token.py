"""Unit tests for EmailVerificationToken."""
import pytest
from apps.accounts.models import EmailVerificationToken


@pytest.mark.django_db
def test_email_verification_token_issuance(doctor_user):
    tok = EmailVerificationToken.issue_for_user(doctor_user, ttl_hours=24)
    assert len(tok.token) > 20
    assert tok.verified_at is None
