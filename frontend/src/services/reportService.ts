import { apiClient } from "./api";

export const reportService = {
  list: () => apiClient.get("/reports/"),
  generate: (payload: {
    report_type: string;
    export_format: string;
    title?: string;
    patient_id?: string;
  }) => apiClient.post("/reports/generate/", payload),
  preview: (id: string) => apiClient.get(`/reports/${id}/preview/`),
  download: (id: string) =>
    apiClient.get(`/reports/${id}/download/`, { responseType: "blob" }),
  remove: (id: string) => apiClient.delete(`/reports/${id}/`),
};
