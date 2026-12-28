"""Management command to seed HealthInsight with RBAC, users, synthetic patients, and ML models."""
import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.administration.models import ApplicationSetting
from apps.clinical_records.models import (
    Allergy,
    ClinicalObservation,
    LaboratoryResult,
    MedicalCondition,
    Medication,
    PatientCondition,
    PatientMedication,
    PatientVisit,
)
from apps.ml_models.services import train_and_register_model
from apps.notifications.models import Notification
from apps.organizations.models import Department, Organization
from apps.patients.models import Patient, PatientContact
from apps.predictions.models import PredictionRecord
from apps.rbac.models import Role, UserRole
from apps.rbac.seed import seed_roles_and_permissions
from apps.risk_monitoring.models import RiskMonitoringRecord, RiskThresholdConfig
from ml.inference.predictor import CLINICAL_SAFETY_DISCLAIMER, categorize_risk


class Command(BaseCommand):
    help = "Seed RBAC roles, demo accounts, synthetic patient data, and initial ML models."

    def add_arguments(self, parser):
        parser.add_argument("--patients", type=int, default=40, help="Number of synthetic patients")
        parser.add_argument("--skip-ml", action="store_true", help="Skip initial ML model training")

    def handle(self, *args, **options):
        self.stdout.write("Seeding RBAC roles and permissions...")
        rbac_summary = seed_roles_and_permissions()
        self.stdout.write(self.style.SUCCESS(f"RBAC ready: {rbac_summary}"))

        org1, _ = Organization.objects.get_or_create(
            code="METRO-GEN",
            defaults={
                "name": "Metro General Hospital",
                "organization_type": Organization.OrganizationType.HOSPITAL,
                "email": "contact@metrogeneral.local",
                "phone": "+91-11-4000-1000",
                "city": "New Delhi",
                "state": "Delhi",
                "country": "India",
            },
        )
        org2, _ = Organization.objects.get_or_create(
            code="CITY-CARE",
            defaults={
                "name": "CityCare Heart & Kidney Institute",
                "organization_type": Organization.OrganizationType.CLINIC,
                "email": "info@citycare.local",
                "phone": "+91-22-4000-2000",
                "city": "Mumbai",
                "state": "Maharashtra",
                "country": "India",
            },
        )

        cardio_dept, _ = Department.objects.get_or_create(
            organization=org1,
            code="CARDIO",
            defaults={"name": "Cardiology", "head_name": "Dr. Ananya Rao"},
        )
        endo_dept, _ = Department.objects.get_or_create(
            organization=org1,
            code="ENDO",
            defaults={"name": "Endocrinology", "head_name": "Dr. Vikram Mehta"},
        )
        nephro_dept, _ = Department.objects.get_or_create(
            organization=org1,
            code="NEPHRO",
            defaults={"name": "Nephrology", "head_name": "Dr. Priya Nair"},
        )
        Department.objects.get_or_create(
            organization=org2,
            code="GEN-MED",
            defaults={"name": "General Medicine", "head_name": "Dr. Rohan Kapoor"},
        )

        demo_users_spec = [
            ("superadmin@healthinsight.local", "Super", "Admin", "super_admin", org1, None, True),
            ("admin@healthinsight.local", "Hospital", "Administrator", "hospital_admin", org1, None, False),
            ("doctor@healthinsight.local", "Ananya", "Rao", "doctor", org1, cardio_dept, False),
            ("analyst@healthinsight.local", "Siddharth", "Verma", "data_analyst", org1, None, False),
            ("patient@healthinsight.local", "Aarav", "Sharma", "patient", org1, cardio_dept, False),
        ]

        created_users = {}
        for email, first, last, role_code, org, dept, is_super in demo_users_spec:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": email.split("@")[0],
                    "first_name": first,
                    "last_name": last,
                    "organization": org,
                    "department": dept,
                    "is_verified": True,
                    "is_active": True,
                    "is_staff": is_super,
                    "is_superuser": is_super,
                    "job_title": role_code.replace("_", " ").title(),
                },
            )
            if created:
                user.set_password("HealthInsight@2026")
                user.save()
            role = Role.objects.get(code=role_code)
            UserRole.objects.get_or_create(user=user, role=role)
            created_users[role_code] = user

        # Seed Medical Conditions & Medications catalogs
        conditions_data = [
            ("E11", "Type 2 Diabetes Mellitus", "Endocrine"),
            ("I10", "Essential Hypertension", "Cardiovascular"),
            ("I25", "Chronic Ischemic Heart Disease", "Cardiovascular"),
            ("N18", "Chronic Kidney Disease", "Renal"),
            ("E78", "Hyperlipidemia", "Metabolic"),
            ("J45", "Asthma", "Respiratory"),
        ]
        conditions = []
        for icd, name, cat in conditions_data:
            cond, _ = MedicalCondition.objects.get_or_create(
                icd10_code=icd, defaults={"name": name, "category": cat}
            )
            conditions.append(cond)

        meds_data = [
            ("Metformin 500mg", "Metformin", "Biguanide", "Tablet"),
            ("Amlodipine 5mg", "Amlodipine", "Calcium Channel Blocker", "Tablet"),
            ("Atorvastatin 20mg", "Atorvastatin", "Statin", "Tablet"),
            ("Lisinopril 10mg", "Lisinopril", "ACE Inhibitor", "Tablet"),
        ]
        meds = []
        for name, generic, cls, form in meds_data:
            m, _ = Medication.objects.get_or_create(
                name=name,
                defaults={"generic_name": generic, "drug_class": cls, "dosage_form": form},
            )
            meds.append(m)

        # Seed Synthetic Patients
        rng = random.Random(42)
        first_names = ["Aarav", "Diya", "Rohan", "Meera", "Kabir", "Neha", "Vikram", "Priya", "Arjun", "Sanya"]
        last_names = ["Sharma", "Patel", "Nair", "Kapoor", "Verma", "Iyer", "Gupta", "Reddy", "Das", "Joshi"]
        blood_groups = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+"]
        depts = [cardio_dept, endo_dept, nephro_dept]

        if Patient.objects.count() == 0:
            doctor = created_users["doctor"]
            patient_user = created_users["patient"]
            for idx in range(options["patients"]):
                is_portal_patient = idx == 0
                fn = "Aarav" if is_portal_patient else rng.choice(first_names)
                ln = "Sharma" if is_portal_patient else rng.choice(last_names)
                age = rng.randint(24, 78)
                dob = date.today() - timedelta(days=age * 365 + rng.randint(0, 300))
                height = round(rng.uniform(152.0, 188.0), 1)
                weight = round(rng.uniform(52.0, 108.0), 1)
                sbp = rng.randint(105, 175)
                dbp = rng.randint(65, 105)
                hr = rng.randint(58, 102)
                dept = rng.choice(depts)
                patient = Patient.objects.create(
                    user=patient_user if is_portal_patient else None,
                    organization=org1,
                    department=dept,
                    assigned_doctor=doctor,
                    first_name=fn,
                    last_name=ln,
                    date_of_birth=dob,
                    sex=rng.choice(["MALE", "FEMALE"]),
                    blood_group=rng.choice(blood_groups),
                    height_cm=height,
                    weight_kg=weight,
                    systolic_bp=sbp,
                    diastolic_bp=dbp,
                    heart_rate=hr,
                    smoking_status=rng.choice(["NEVER", "FORMER", "CURRENT"]),
                    status=Patient.PatientStatus.ACTIVE,
                )
                PatientContact.objects.create(
                    patient=patient,
                    email=patient_user.email if is_portal_patient else f"patient{idx+1}@synthetic.local",
                    phone=f"+91-98000{idx:05d}",
                    city="New Delhi",
                    state="Delhi",
                    country="India",
                )
                # Clinical records
                PatientCondition.objects.create(
                    patient=patient,
                    condition=rng.choice(conditions),
                    diagnosed_date=date.today() - timedelta(days=rng.randint(30, 900)),
                    severity=rng.choice(["MILD", "MODERATE", "SEVERE"]),
                    recorded_by=doctor,
                )
                if idx % 3 == 0:
                    Allergy.objects.create(
                        patient=patient,
                        allergen=rng.choice(["Penicillin", "Sulfa Drugs", "Latex", "Aspirin"]),
                        reaction="Skin rash",
                        severity="MODERATE",
                        recorded_by=doctor,
                    )
                PatientMedication.objects.create(
                    patient=patient,
                    medication=rng.choice(meds),
                    dosage="1 tablet",
                    frequency="Once daily",
                    prescribed_by=doctor,
                )
                glucose = round(rng.uniform(82.0, 210.0), 1)
                chol = round(rng.uniform(145.0, 290.0), 1)
                hba1c = round(4.8 + (glucose - 80) * 0.025, 2)
                ClinicalObservation.objects.create(
                    patient=patient,
                    recorded_by=doctor,
                    systolic_bp=sbp,
                    diastolic_bp=dbp,
                    heart_rate=hr,
                    temperature_c=round(rng.uniform(36.3, 37.3), 1),
                    spo2_percent=round(rng.uniform(95.0, 99.5), 1),
                    glucose_mg_dl=glucose,
                    cholesterol_mg_dl=chol,
                    creatinine_mg_dl=round(rng.uniform(0.7, 2.1), 2),
                    hba1c_percent=hba1c,
                )
                PatientVisit.objects.create(
                    patient=patient,
                    doctor=doctor,
                    department=dept,
                    visit_type=rng.choice(["OUTPATIENT", "TELEHEALTH"]),
                    visit_date=timezone.now() - timedelta(days=rng.randint(1, 120)),
                    chief_complaint="Routine metabolic and cardiovascular screening",
                    diagnosis_summary="Stable; continue monitoring indicators.",
                )
                LaboratoryResult.objects.create(
                    patient=patient,
                    ordered_by=doctor,
                    test_name="Fasting Blood Glucose",
                    test_code="FBG",
                    value_numeric=glucose,
                    unit="mg/dL",
                    reference_range="70 - 99 mg/dL",
                    is_abnormal=glucose > 125.0,
                )

        # Seed Risk Thresholds & Settings
        for disease in ("DIABETES", "CARDIOVASCULAR", "HYPERTENSION", "CKD"):
            RiskThresholdConfig.objects.get_or_create(
                organization=org1,
                disease_type=disease,
                defaults={
                    "moderate_threshold": 0.25,
                    "high_threshold": 0.50,
                    "critical_threshold": 0.75,
                },
            )

        ApplicationSetting.objects.get_or_create(
            key="data_retention_days",
            defaults={
                "value": {"days": 2555},
                "category": "COMPLIANCE",
                "description": "Minimum clinical record retention duration in days.",
            },
        )
        ApplicationSetting.objects.get_or_create(
            key="ml_require_clinician_review",
            defaults={
                "value": {"enabled": True},
                "category": "CLINICAL_SAFETY",
                "description": "Require clinician sign-off before patients can view ML risk estimates.",
            },
        )

        # Train initial ML models for all 4 diseases
        if not options["skip_ml"]:
            self.stdout.write("Training initial ML risk models...")
            for disease in ("DIABETES", "CARDIOVASCULAR", "HYPERTENSION", "CKD"):
                mv = train_and_register_model(
                    disease_type=disease,
                    algorithm="random_forest",
                    trained_by=created_users["super_admin"],
                    set_production=True,
                )
                self.stdout.write(f"  Trained {disease}: {mv.version} (ROC-AUC={mv.metrics.roc_auc})")

            # Seed sample predictions & risk monitoring records for first 10 patients
            if PredictionRecord.objects.count() == 0:
                from apps.ml_models.models import ModelVersion

                cvd_mv = ModelVersion.objects.filter(
                    ml_model__disease_type="CARDIOVASCULAR", is_production=True
                ).first()
                for idx, p in enumerate(Patient.objects.all()[:10]):
                    prob = round(0.18 + (idx * 0.07) % 0.75, 4)
                    cat = categorize_risk(prob)
                    PredictionRecord.objects.create(
                        patient=p,
                        requested_by=created_users["doctor"],
                        model_version=cvd_mv,
                        disease_type="CARDIOVASCULAR",
                        input_features={"age": p.age, "bmi": p.bmi or 25.0, "systolic_bp": p.systolic_bp or 120},
                        risk_category=cat,
                        probability=prob,
                        contributing_features=[{"feature": "systolic_bp", "importance": 0.34}],
                        disclaimer=CLINICAL_SAFETY_DISCLAIMER,
                        clinician_reviewed=(idx == 0),
                        reviewed_by=created_users["doctor"] if idx == 0 else None,
                        approved_for_patient=(idx == 0),
                    )
                    RiskMonitoringRecord.objects.create(
                        patient=p,
                        disease_type="CARDIOVASCULAR",
                        risk_level=cat,
                        risk_score=prob,
                        requires_review=cat in ("HIGH", "CRITICAL"),
                        notes="Baseline risk segmentation.",
                    )

        # Welcome notification
        for user in created_users.values():
            if not Notification.objects.filter(user=user).exists():
                Notification.objects.create(
                    user=user,
                    title="Welcome to HealthInsight",
                    message="Your account is configured with role-based access controls.",
                    category=Notification.Category.ACCOUNT,
                )

        self.stdout.write(self.style.SUCCESS("HealthInsight database seeding complete!"))
