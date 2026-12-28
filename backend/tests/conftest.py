"""Shared pytest fixtures for HealthInsight backend tests."""
from datetime import date

import pytest
from apps.accounts.models import User
from apps.organizations.models import Department, Organization
from apps.patients.models import Patient, PatientContact
from apps.rbac.models import Role, UserRole
from apps.rbac.seed import seed_roles_and_permissions
from rest_framework.test import APIClient


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def rbac_seeded(db):
    return seed_roles_and_permissions()


@pytest.fixture
def org_metro(db) -> Organization:
    return Organization.objects.create(
        name="Metro General Hospital",
        code="METRO-TEST",
        city="New Delhi",
        state="Delhi",
    )


@pytest.fixture
def org_city(db) -> Organization:
    return Organization.objects.create(
        name="CityCare Clinic",
        code="CITY-TEST",
        city="Mumbai",
        state="Maharashtra",
    )


@pytest.fixture
def dept_cardio(db, org_metro: Organization) -> Department:
    return Department.objects.create(
        organization=org_metro,
        name="Cardiology",
        code="CARDIO",
    )


def _make_user(email: str, role_code: str, org: Organization | None = None, is_super: bool = False) -> User:
    seed_roles_and_permissions()
    user = User.objects.create_user(
        email=email,
        password="TestPassword@2026",
        first_name=role_code.title(),
        last_name="Tester",
        organization=org,
        is_verified=True,
        is_staff=is_super,
        is_superuser=is_super,
    )
    role = Role.objects.get(code=role_code)
    UserRole.objects.create(user=user, role=role)
    return user


@pytest.fixture
def super_admin_user(db, org_metro) -> User:
    return _make_user("super@test.local", "super_admin", org_metro, is_super=True)


@pytest.fixture
def hospital_admin_user(db, org_metro) -> User:
    return _make_user("hadmin@test.local", "hospital_admin", org_metro)


@pytest.fixture
def doctor_user(db, org_metro) -> User:
    return _make_user("doctor@test.local", "doctor", org_metro)


@pytest.fixture
def analyst_user(db, org_metro) -> User:
    return _make_user("analyst@test.local", "data_analyst", org_metro)


@pytest.fixture
def patient_user(db, org_metro) -> User:
    return _make_user("patient@test.local", "patient", org_metro)


@pytest.fixture
def other_patient_user(db, org_metro) -> User:
    return _make_user("other_patient@test.local", "patient", org_metro)


@pytest.fixture
def sample_patient(db, org_metro, dept_cardio, doctor_user, patient_user) -> Patient:
    p = Patient.objects.create(
        user=patient_user,
        organization=org_metro,
        department=dept_cardio,
        assigned_doctor=doctor_user,
        first_name="Aarav",
        last_name="Sharma",
        date_of_birth=date(1985, 6, 15),
        sex="MALE",
        blood_group="O+",
        height_cm=175.0,
        weight_kg=78.0,
        systolic_bp=128,
        diastolic_bp=84,
        heart_rate=74,
    )
    PatientContact.objects.create(patient=p, email=patient_user.email, phone="+91-9999900001")
    return p
