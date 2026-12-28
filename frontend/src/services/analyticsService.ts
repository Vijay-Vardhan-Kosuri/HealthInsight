import { apiClient } from "./api";

export const analyticsService = {
  getDashboard: (params?: Record<string, string>) =>
    apiClient.get("/analytics/dashboard/", { params }),
  exportCSV: (params?: Record<string, string>) =>
    apiClient.get("/analytics/export/", { params, responseType: "blob" }),
  getMyHealth: () => apiClient.get("/analytics/my-health/"),
};
