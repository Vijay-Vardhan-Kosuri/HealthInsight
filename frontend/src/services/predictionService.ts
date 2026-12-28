import { apiClient } from "./api";
import { PredictionRecord } from "../types";

export const predictionService = {
  list: (params?: Record<string, string>) => apiClient.get("/predictions/", { params }),
  run: (payload: {
    disease_type: string;
    patient_id?: string | null;
    model_version_id?: string | null;
    features: Record<string, string | number>;
  }) => apiClient.post<PredictionRecord>("/predictions/run/", payload),
  review: (id: string, approvedForPatient: boolean, reviewNotes = "") =>
    apiClient.post<PredictionRecord>(`/predictions/${id}/review/`, {
      approved_for_patient: approvedForPatient,
      review_notes: reviewNotes,
    }),
  listModels: () => apiClient.get("/models/"),
  listVersions: (diseaseType?: string) =>
    apiClient.get("/models/versions/", {
      params: diseaseType ? { disease_type: diseaseType } : undefined,
    }),
  trainModel: (diseaseType: string, algorithm: string, setProduction = true) =>
    apiClient.post("/models/train/", {
      disease_type: diseaseType,
      algorithm,
      set_production: setProduction,
    }),
  activateVersion: (versionId: string) =>
    apiClient.post("/models/activate-version/", { version_id: versionId }),
};
