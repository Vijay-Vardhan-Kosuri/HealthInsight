import { apiClient } from "./api";

export const edaService = {
  listDatasets: () => apiClient.get("/datasets/"),
  uploadDataset: (formData: FormData) =>
    apiClient.post("/datasets/", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),
  validateDataset: (id: string) => apiClient.post(`/datasets/${id}/validate/`),
  previewDataset: (id: string) => apiClient.get(`/datasets/${id}/preview/`),
  listJobs: () => apiClient.get("/eda/jobs/"),
  runJob: (datasetId: string, jobType = "FULL_EDA") =>
    apiClient.post("/eda/jobs/", { dataset: datasetId, job_type: jobType }),
  downloadJobReport: (jobId: string) =>
    apiClient.get(`/eda/jobs/${jobId}/download/`, { responseType: "blob" }),
  compareDatasets: (dataset1Id: string, dataset2Id: string) =>
    apiClient.post("/eda/compare-datasets/", {
      dataset_1_id: dataset1Id,
      dataset_2_id: dataset2Id,
    }),
};
