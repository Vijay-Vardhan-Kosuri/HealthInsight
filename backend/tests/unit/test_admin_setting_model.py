"""Unit tests for ApplicationSetting model."""
import pytest
from apps.administration.models import ApplicationSetting


@pytest.mark.django_db
def test_application_setting_str():
    s = ApplicationSetting.objects.create(
        key="max_login_attempts", value={"count": 5}, category="SECURITY"
    )
    assert str(s) == "SECURITY:max_login_attempts"
