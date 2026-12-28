import { apiClient } from "./api";

export const clinicalService = {
  listConditionsCatalog: () => apiClient.get("/medical-history/conditions-catalog/"),
  listMedicationsCatalog: () => apiClient.get("/medical-history/medications-catalog/"),
  listPatientConditions: (patientId: string) =>
    apiClient.get(`/medical-history/conditions/?patient=${patientId}`),
  addPatientCondition: (payload: Record<string, unknown>) =>
    apiClient.post("/medical-history/conditions/", payload),
  listAllergies: (patientId: string) =>
    apiClient.get(`/medical-history/allergies/?patient=${patientId}`),
  addAllergy: (payload: Record<string, unknown>) =>
    apiClient.post("/medical-history/allergies/", payload),
  listMedications: (patientId: string) =>
    apiClient.get(`/medical-history/medications/?patient=${patientId}`),
  prescribeMedication: (payload: Record<string, unknown>) =>
    apiClient.post("/medical-history/medications/", payload),
  listObservations: (patientId: string) =>
    apiClient.get(`/clinical-observations/?patient=${patientId}`),
  addObservation: (payload: Record<string, unknown>) =>
    apiClient.post("/clinical-observations/", payload),
  listVisits: (patientId: string) =>
    apiClient.get(`/medical-history/visits/?patient=${patientId}`),
  listLabs: (patientId: string) =>
    apiClient.get(`/medical-history/labs/?patient=${patientId}`),
};
