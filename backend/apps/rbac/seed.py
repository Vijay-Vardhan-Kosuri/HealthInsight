"""Idempotent RBAC seeder defining the 5 core roles and all module permissions."""
from typing import Any

from common.permissions import (
    ROLE_DATA_ANALYST,
    ROLE_DOCTOR,
    ROLE_HOSPITAL_ADMIN,
    ROLE_PATIENT,
    ROLE_SUPER_ADMIN,
)

from .models import Permission, Role, RolePermission

DEFAULT_PERMISSIONS = [
    # Patients
    ("patients.view", "View Patients", "patients", "View authorized patient profiles and directory."),
    ("patients.create", "Register Patients", "patients", "Create new patient registrations."),
    ("patients.update", "Update Patients", "patients", "Edit patient demographics and vitals."),
    ("patients.archive", "Archive Patients", "patients", "Archive or restore patient records per retention policy."),
    # Clinical Records
    ("clinical.view", "View Clinical Records", "clinical_records", "View medical history, allergies, medications, and labs."),
    ("clinical.manage", "Manage Clinical Records", "clinical_records", "Add/update conditions, allergies, medications, observations, visits."),
    # Analytics
    ("analytics.view", "View Analytics Dashboard", "analytics", "Access healthcare analytics KPIs and charts."),
    ("analytics.export", "Export Analytics", "analytics", "Export analytics summaries and datasets."),
    # Datasets & EDA
    ("datasets.view", "View Datasets", "datasets", "View uploaded analytical datasets."),
    ("datasets.upload", "Upload Datasets", "datasets", "Upload and validate CSV datasets."),
    ("eda.run", "Run Exploratory Data Analysis", "eda", "Execute descriptive statistics, correlation, and data quality jobs."),
    # ML & Predictions
    ("predictions.request", "Request Risk Predictions", "predictions", "Generate ML health-risk predictions for authorized patients."),
    ("predictions.view", "View Risk Predictions", "predictions", "View prediction outputs and contributing factors."),
    ("predictions.approve_patient", "Approve Prediction for Patient", "predictions", "Approve prediction reports for patient portal visibility."),
    ("ml_models.view", "View ML Models", "ml_models", "View registered ML models, versions, and evaluation metrics."),
    ("ml_models.manage", "Manage ML Models", "ml_models", "Train, evaluate, compare, and activate ML model versions."),
    # Risk Monitoring
    ("risk_monitoring.view", "View Risk Monitoring", "risk_monitoring", "View patient risk segments and clinical indicator trends."),
    ("risk_monitoring.manage", "Manage Risk Monitoring", "risk_monitoring", "Configure thresholds and mark clinician reviews."),
    # Reports
    ("reports.view", "View Reports", "reports", "View and download generated reports."),
    ("reports.generate", "Generate Reports", "reports", "Generate PDF, CSV, and Excel reports."),
    ("reports.delete", "Delete Reports", "reports", "Delete generated reports."),
    # Notifications
    ("notifications.view", "View Notifications", "notifications", "View personal notifications."),
    # Audit & Administration
    ("audit.view", "View Audit Logs", "audit", "Inspect security and access audit logs."),
    ("users.view", "View Users", "accounts", "View user accounts within authorized scope."),
    ("users.manage", "Manage Users", "accounts", "Create, update, activate/deactivate user accounts."),
    ("roles.view", "View Roles", "rbac", "View roles and permission matrices."),
    ("roles.manage", "Manage Roles & Permissions", "rbac", "Create roles and update permission assignments."),
    ("organizations.manage", "Manage Organizations", "organizations", "Manage healthcare organizations and departments."),
    ("settings.manage", "Manage Application Settings", "administration", "Configure system, retention, and backup settings."),
]

ROLE_DEFINITIONS: list[dict[str, Any]] = [
    {
        "code": ROLE_SUPER_ADMIN,
        "name": "Super Admin",
        "description": "Full platform access across all organizations, RBAC, ML models, audit logs, and system settings.",
        "is_system_role": True,
        "permissions": [p[0] for p in DEFAULT_PERMISSIONS],
    },
    {
        "code": ROLE_HOSPITAL_ADMIN,
        "name": "Hospital Administrator",
        "description": "Manages hospital operations, staff, departments, patient registrations, and organization analytics.",
        "is_system_role": True,
        "permissions": [
            "patients.view",
            "patients.create",
            "patients.update",
            "patients.archive",
            "clinical.view",
            "analytics.view",
            "analytics.export",
            "predictions.view",
            "risk_monitoring.view",
            "reports.view",
            "reports.generate",
            "reports.delete",
            "notifications.view",
            "audit.view",
            "users.view",
            "users.manage",
            "roles.view",
        ],
    },
    {
        "code": ROLE_DOCTOR,
        "name": "Doctor / Healthcare Professional",
        "description": "Manages authorized patient records, clinical observations, risk predictions, and patient reports.",
        "is_system_role": True,
        "permissions": [
            "patients.view",
            "patients.create",
            "patients.update",
            "clinical.view",
            "clinical.manage",
            "analytics.view",
            "predictions.request",
            "predictions.view",
            "predictions.approve_patient",
            "ml_models.view",
            "risk_monitoring.view",
            "risk_monitoring.manage",
            "reports.view",
            "reports.generate",
            "notifications.view",
        ],
    },
    {
        "code": ROLE_DATA_ANALYST,
        "name": "Data Analyst",
        "description": "Performs exploratory data analysis, evaluates ML models, and exports de-identified analytical datasets.",
        "is_system_role": True,
        "permissions": [
            "analytics.view",
            "analytics.export",
            "datasets.view",
            "datasets.upload",
            "eda.run",
            "predictions.view",
            "ml_models.view",
            "ml_models.manage",
            "risk_monitoring.view",
            "reports.view",
            "reports.generate",
            "notifications.view",
        ],
    },
    {
        "code": ROLE_PATIENT,
        "name": "Patient",
        "description": "Views personal profile, medical history, health indicators, and clinician-approved prediction reports.",
        "is_system_role": True,
        "permissions": [
            "patients.view",
            "clinical.view",
            "predictions.view",
            "reports.view",
            "notifications.view",
        ],
    },
]


def seed_roles_and_permissions() -> dict[str, int]:
    """Create or update all default permissions, roles, and role-permission mappings."""
    perm_map: dict[str, Permission] = {}
    for code, name, module, description in DEFAULT_PERMISSIONS:
        perm, _ = Permission.objects.update_or_create(
            code=code,
            defaults={"name": name, "module": module, "description": description},
        )
        perm_map[code] = perm

    roles_created = 0
    for role_def in ROLE_DEFINITIONS:
        role, created = Role.objects.update_or_create(
            code=role_def["code"],
            defaults={
                "name": role_def["name"],
                "description": role_def["description"],
                "is_system_role": role_def["is_system_role"],
                "is_active": True,
            },
        )
        if created:
            roles_created += 1
        for perm_code in role_def["permissions"]:
            if perm_code in perm_map:
                RolePermission.objects.get_or_create(role=role, permission=perm_map[perm_code])

    return {"permissions": len(perm_map), "roles_created": roles_created}
