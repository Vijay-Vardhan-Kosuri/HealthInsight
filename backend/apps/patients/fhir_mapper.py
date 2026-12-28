"""HL7 FHIR R4 resource mapper for interoperable patient health record export."""
from typing import Any

from apps.clinical_records.models import Allergy, ClinicalObservation, PatientCondition
from apps.patients.models import Patient


def patient_to_fhir_bundle(patient: Patient) -> dict[str, Any]:
    """Serialize a Patient and their clinical records into an HL7 FHIR R4 Bundle."""
    entries: list[dict[str, Any]] = []

    fhir_patient = {
        "resourceType": "Patient",
        "id": str(patient.id),
        "identifier": [
            {
                "system": "urn:healthinsight:patient-code",
                "value": patient.patient_code,
            }
        ],
        "active": not patient.is_archived,
        "name": [
            {
                "use": "official",
                "family": patient.last_name,
                "given": [patient.first_name],
            }
        ],
        "gender": patient.sex.lower(),
        "birthDate": patient.date_of_birth.isoformat(),
    }
    entries.append({"resource": fhir_patient})

    for pc in PatientCondition.objects.filter(patient=patient).select_related("condition"):
        entries.append(
            {
                "resource": {
                    "resourceType": "Condition",
                    "id": str(pc.id),
                    "clinicalStatus": {"text": pc.status.lower()},
                    "code": {
                        "coding": [
                            {
                                "system": "http://hl7.org/fhir/sid/icd-10-cm",
                                "code": pc.condition.icd10_code,
                                "display": pc.condition.name,
                            }
                        ]
                    },
                    "subject": {"reference": f"Patient/{patient.id}"},
                }
            }
        )

    for obs in ClinicalObservation.objects.filter(patient=patient)[:20]:
        if obs.systolic_bp is not None and obs.diastolic_bp is not None:
            entries.append(
                {
                    "resource": {
                        "resourceType": "Observation",
                        "id": str(obs.id),
                        "status": "final",
                        "code": {"text": "Blood Pressure"},
                        "effectiveDateTime": obs.observed_at.isoformat(),
                        "subject": {"reference": f"Patient/{patient.id}"},
                        "component": [
                            {
                                "code": {"text": "Systolic"},
                                "valueQuantity": {"value": obs.systolic_bp, "unit": "mmHg"},
                            },
                            {
                                "code": {"text": "Diastolic"},
                                "valueQuantity": {"value": obs.diastolic_bp, "unit": "mmHg"},
                            },
                        ],
                    }
                }
            )

    for al in Allergy.objects.filter(patient=patient, is_active=True):
        entries.append(
            {
                "resource": {
                    "resourceType": "AllergyIntolerance",
                    "id": str(al.id),
                    "code": {"text": al.allergen},
                    "criticality": "high" if al.severity in ("SEVERE", "LIFE_THREATENING") else "low",
                    "patient": {"reference": f"Patient/{patient.id}"},
                }
            }
        )

    return {
        "resourceType": "Bundle",
        "type": "collection",
        "total": len(entries),
        "entry": entries,
    }
