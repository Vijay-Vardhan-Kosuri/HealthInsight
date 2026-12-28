"""Unit tests for Department unique code per organization constraint."""
import pytest
from apps.organizations.models import Department
from django.db import IntegrityError


@pytest.mark.django_db
def test_department_code_unique_per_organization(org_metro, org_city):
    Department.objects.create(organization=org_metro, name="Radiology", code="RAD")
    # Same code allowed in different org
    d2 = Department.objects.create(organization=org_city, name="Radiology", code="RAD")
    assert d2.code == "RAD"
    # Duplicate code in same org fails
    with pytest.raises(IntegrityError):
        Department.objects.create(organization=org_metro, name="Radiology 2", code="RAD")
