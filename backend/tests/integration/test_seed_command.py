"""Integration test for the seed_healthinsight management command."""
import pytest
from apps.accounts.models import User
from apps.patients.models import Patient
from apps.rbac.models import Role
from django.core.management import call_command


@pytest.mark.django_db
def test_seed_healthinsight_command_creates_roles_users_and_patients():
    call_command("seed_healthinsight", patients=5, skip_ml=True)
    assert Role.objects.count() == 5
    assert User.objects.filter(email="superadmin@healthinsight.local").exists()
    assert Patient.objects.count() == 5
