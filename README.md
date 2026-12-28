# HealthInsight – Healthcare Analytics & Risk Prediction Platform

HealthInsight is a production-style full-stack healthcare analytics, patient management, exploratory data analysis (EDA), and machine learning risk screening platform built with **Django 5 / Django REST Framework**, **React 18 / TypeScript / Vite**, **PostgreSQL**, **Celery / Redis**, and **Scikit-learn**.

> **Clinical Safety Notice:** All machine learning risk predictions in HealthInsight are strictly for analytical screening and clinician decision-support. They are **not** confirmed medical diagnoses and never recommend medication or treatment.

---

## Architecture Overview

- **Backend (`backend/`)**: Modular Django + DRF REST API with 15 domain apps (`accounts`, `rbac`, `organizations`, `patients`, `clinical_records`, `analytics`, `datasets`, `eda`, `predictions`, `ml_models`, `risk_monitoring`, `reports`, `notifications`, `audit`, `administration`), JWT authentication + TOTP MFA, granular RBAC, organization isolation, immutable audit logs, and Swagger/OpenAPI documentation (`/api/docs/`).
- **Machine Learning (`ml/`)**: Clinically scoped Scikit-learn pipelines for **Diabetes**, **Cardiovascular**, **Hypertension**, and **Chronic Kidney Disease (CKD)** using Logistic Regression, Decision Tree, Random Forest, SVM, and Gradient Boosting, with calibration, subgroup fairness auditing, and PSI/KS drift detection.
- **Frontend (`frontend/`)**: Responsive React + TypeScript + Recharts clinical workspace with 22 pages, role-based navigation, loading/empty/error states, confirmation dialogs, and interactive data visualizations.
- **CI/CD (`.github/workflows/ci.yml`)**: Automated GitHub Actions pipeline running `ruff`, `mypy`, Django system checks & PostgreSQL migrations, `pytest` with coverage, TypeScript typecheck, Vitest, and Vite production build.

---

## Demo Accounts (Seeded)

All seeded demo accounts use password: **`HealthInsight@2026`**

| Role | Email | Capabilities |
| :--- | :--- | :--- |
| **Super Admin** | `superadmin@healthinsight.local` | Full platform access, RBAC, orgs, ML models, audit logs, system settings |
| **Hospital Administrator** | `admin@healthinsight.local` | Hospital operations, staff/users, departments, patients, org analytics, reports |
| **Doctor / Clinician** | `doctor@healthinsight.local` | Patient records, clinical observations, risk predictions, clinician reviews |
| **Data Analyst** | `analyst@healthinsight.local` | De-identified analytics, CSV uploads, EDA, ML training & comparison |
| **Patient** | `patient@healthinsight.local` | Personal profile, medical history, approved prediction reports |

---

## Local Execution Instructions (Windows PowerShell)

### Option A: Quick Localhost Run (Zero External Services Required)

HealthInsight supports running directly on localhost using SQLite + in-memory cache + eager Celery tasks when PostgreSQL/Redis are not installed locally:

```powershell
# 1. Clone and enter repository
cd healthinsight

# 2. Create and activate Python virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install backend dependencies
pip install -r backend\requirements\dev.txt

# 4. Configure environment for local quickstart
Copy-Item .env.example .env
$env:USE_SQLITE="True"
$env:CELERY_TASK_ALWAYS_EAGER="True"

# 5. Run database migrations and seed demo data + ML models
cd backend
python manage.py migrate
python manage.py seed_healthinsight

# 6. Start Django backend server (Terminal 1)
python manage.py runserver 0.0.0.0:8000
```

In a **second PowerShell terminal** (Frontend):

```powershell
cd healthinsight\frontend
npm.cmd install
npm.cmd run dev
```

Open **`http://localhost:5173`** in your browser.
API Swagger Docs: **`http://localhost:8000/api/docs/`**

---

### Option B: Full PostgreSQL + Redis + Celery (Localhost)

1. Ensure **PostgreSQL 16+** and **Redis 7+** are running locally.
2. Create the PostgreSQL database and user matching `.env`:
   ```sql
   CREATE USER healthinsight_user WITH PASSWORD 'change-me-postgres-password';
   CREATE DATABASE healthinsight OWNER healthinsight_user;
   ```
3. In `.env`, ensure `USE_SQLITE=False` and `CELERY_TASK_ALWAYS_EAGER=False`.
4. Run migrations and seed:
   ```powershell
   cd backend
   ..\.venv\Scripts\python.exe manage.py migrate
   ..\.venv\Scripts\python.exe manage.py seed_healthinsight
   ```
5. Start services in 3 PowerShell terminals:
   - Terminal 1 (Backend): `..\.venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000`
   - Terminal 2 (Celery Worker): `..\.venv\Scripts\celery.exe -A config worker -l info --pool=solo`
   - Terminal 3 (Frontend): `cd frontend; npm.cmd run dev`

---

### Option C: Docker Compose (PostgreSQL + Redis + Backend + Celery + Frontend)

```powershell
Copy-Item .env.example .env
docker compose up --build -d
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py seed_healthinsight
```

---

## Running Automated Tests

```powershell
# Backend & ML Pytest suite
.\.venv\Scripts\pytest.exe backend\tests ml\tests

# Backend & ML with coverage report
.\.venv\Scripts\pytest.exe backend\tests ml\tests --cov=backend/apps --cov=backend/common --cov=ml --cov-report=term-missing

# Frontend Vitest suite
cd frontend
npm.cmd test

# Frontend TypeScript & Vite production build
npm.cmd run build

# Playwright End-to-End tests (with backend & frontend running)
npx.cmd playwright test
```
