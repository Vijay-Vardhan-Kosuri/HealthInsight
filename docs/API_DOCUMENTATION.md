# HealthInsight REST API Documentation

Interactive OpenAPI 3.0 documentation is served live by `drf-spectacular`:
- **Swagger UI**: `GET /api/docs/`
- **ReDoc**: `GET /api/redoc/`
- **OpenAPI Schema JSON/YAML**: `GET /api/schema/`

## Endpoint Modules

| Module | Base URL | Auth & RBAC |
| :--- | :--- | :--- |
| Authentication | `/api/auth/` | Public (`login`, `register`, `password-reset`, `verify-email`) & Authenticated (`me`, `logout`, `change-password`, `mfa/*`, `login-history`) |
| User Management | `/api/users/` | `super_admin`, `hospital_admin` (org-scoped; cannot modify Super Admin) |
| Roles & Permissions | `/api/roles/`, `/api/permissions/` | `super_admin` (read/write), `hospital_admin` (read-only) |
| Organizations | `/api/organizations/` | `super_admin` (all), `hospital_admin` (own org + departments) |
| Patients | `/api/patients/` | `super_admin`, `hospital_admin`, `doctor`, `patient` (own record only); `data_analyst` denied |
| Clinical Records | `/api/medical-history/`, `/api/clinical-observations/` | Clinical staff (read/write), `patient` (own read-only), `data_analyst` denied |
| Analytics | `/api/analytics/` | `dashboard/` & `export/` for staff + analysts; `my-health/` for patients |
| Datasets | `/api/datasets/` | `super_admin`, `hospital_admin`, `doctor`, `data_analyst` |
| Exploratory Data Analysis | `/api/eda/` | `jobs/`, `jobs/{id}/download/`, `compare-datasets/` |
| ML Models | `/api/models/` | `versions/`, `train/`, `activate-version/`, `compare/` |
| Risk Predictions | `/api/predictions/` | `run/`, `review/` (clinician sign-off & patient portal approval) |
| Risk Monitoring | `/api/risk-monitoring/` | `summary/`, `{id}/mark-reviewed/`, `thresholds/` |
| Reports | `/api/reports/` | `generate/` (PDF, CSV, XLSX), `{id}/preview/`, `{id}/download/` |
| Notifications | `/api/notifications/` | User-scoped (`mark-read`, `mark-all-read`, `archive`, `unread-count`) |
| Audit Logs | `/api/audit-logs/` | Immutable read-only + `export/` CSV for `super_admin` & `hospital_admin` |
| Administration | `/api/settings/` | `system-overview/` & key-value settings for `super_admin` |
