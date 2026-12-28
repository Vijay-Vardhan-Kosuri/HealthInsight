import { apiClient } from "./api";

export const adminService = {
  listUsers: (params?: Record<string, string>) => apiClient.get("/users/", { params }),
  createUser: (payload: Record<string, unknown>) => apiClient.post("/users/", payload),
  activateUser: (id: string) => apiClient.post(`/users/${id}/activate/`),
  deactivateUser: (id: string) => apiClient.post(`/users/${id}/deactivate/`),
  assignRoles: (id: string, roleCodes: string[]) =>
    apiClient.post(`/users/${id}/assign-roles/`, { role_codes: roleCodes }),
  listRoles: () => apiClient.get("/roles/"),
  listPermissions: () => apiClient.get("/permissions/?page_size=100"),
  updateRolePermissions: (roleId: string, permissionCodes: string[]) =>
    apiClient.put(`/roles/${roleId}/permissions/`, { permission_codes: permissionCodes }),
  listAuditLogs: (params?: Record<string, string | number>) =>
    apiClient.get("/audit-logs/", { params }),
  exportAuditLogs: () => apiClient.get("/audit-logs/export/", { responseType: "blob" }),
  getSystemOverview: () => apiClient.get("/settings/system-overview/"),
  listSettings: () => apiClient.get("/settings/"),
  createSetting: (payload: Record<string, unknown>) => apiClient.post("/settings/", payload),
};
