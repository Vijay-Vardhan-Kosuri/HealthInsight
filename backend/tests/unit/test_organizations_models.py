"""Unit tests for Organization model."""
import pytest
from apps.organizations.models import Organization
from django.db import IntegrityError


@pytest.mark.django_db
def test_organization_unique_code_constraint():
    Organization.objects.create(name="Org One", code="ORG-1")
    with pytest.raises(IntegrityError):
        Organization.objects.create(name="Org Two", code="ORG-1")
