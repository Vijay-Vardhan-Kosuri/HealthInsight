import { apiClient } from "./api";
import { PaginatedResponse, Patient } from "../types";

export const patientService = {
  list: (params?: Record<string, string | number>) =>
    apiClient.get<PaginatedResponse<Patient>>("/patients/", { params }),
  get: (id: string) => apiClient.get<Patient>(`/patients/${id}/`),
  create: (payload: Record<string, unknown>) => apiClient.post<Patient>("/patients/", payload),
  update: (id: string, payload: Record<string, unknown>) =>
    apiClient.patch<Patient>(`/patients/${id}/`, payload),
  archive: (id: string) => apiClient.post<Patient>(`/patients/${id}/archive/`),
  restore: (id: string) => apiClient.post<Patient>(`/patients/${id}/restore/`),
  updateContact: (id: string, payload: Record<string, string>) =>
    apiClient.patch(`/patients/${id}/update-contact/`, payload),
};
