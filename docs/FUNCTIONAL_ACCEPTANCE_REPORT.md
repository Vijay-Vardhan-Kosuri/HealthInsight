# HealthInsight Functional Acceptance Criteria Report

## Module Verification Matrix

| Module | Acceptance Criteria | Verification Method | Status |
| :--- | :--- | :--- | :--- |
| **1. Authentication** | Login, JWT refresh, logout blacklist, registration, password reset, TOTP MFA, lockout after 5 failures | Automated API & UI tests (`test_auth_login.py`, `test_auth_mfa.py`, `LoginPage.test.tsx`) | Verified |
| **2. RBAC & Isolation** | 5 roles enforced on API & UI; patients isolated to own records; org isolation; Hospital Admin blocked from Super Admin; Data Analyst blocked from PII | Automated security & boundary tests (`test_rbac_boundaries.py`, `test_patients_isolation.py`, `ProtectedRoute.test.tsx`) | Verified |
| **3. Patient Management** | Sequential patient IDs, auto-BMI, search, filters, pagination, archive/restore, contact updates, documents | `test_patients_crud.py`, `test_patient_documents_api.py`, `PatientDirectoryPage.test.tsx` | Verified |
| **4. Clinical Records** | Conditions, allergies, medications, observations, visits, lab results, eGFR/BP/FINDRISC/CCI calculators | `test_clinical_records.py`, `test_clinical_calculators.py`, `MedicalHistoryPage.test.tsx` | Verified |
| **5. Healthcare Analytics** | Live DB KPIs, age/gender/BP/disease/trend charts, date/dept/condition filters, CSV export | `test_analytics_dashboard.py`, `test_analytics_filtering.py`, `HealthcareAnalyticsPage.test.tsx` | Verified |
| **6. EDA & Datasets** | CSV upload & PII check, missing values, duplicates, IQR outliers, descriptive stats, correlation, CSV download | `test_datasets_eda.py`, `test_dataset_pii_detection.py`, `DataExplorationPage.test.tsx` | Verified |
| **7. ML Risk Prediction** | 4 scoped models (Diabetes, CVD, HTN, CKD), 5 algorithms, bounds validation, safety disclaimer, clinician review | `test_ml_pipeline.py`, `test_predictions_safety.py`, `RiskPredictionPage.test.tsx` | Verified |
| **8. Risk Monitoring** | Automated segmentation from predictions, pending review queue, configurable thresholds | `test_risk_monitoring.py`, `test_risk_thresholds_api.py`, `RiskMonitoringPage.test.tsx` | Verified |
| **9. Reports & Exports** | PDF, CSV, and XLSX generation, preview, download, RBAC-gated deletion | `test_reports_export.py`, `test_report_deletion_rbac.py`, `ReportsPage.test.tsx` | Verified |
| **10. Notifications, Audit & Admin** | Unread/read/archived lifecycle, immutable AuditLog, 403 middleware logging, system overview & settings | `test_notifications.py`, `test_audit_immutability.py`, `test_administration_settings.py` | Verified |
