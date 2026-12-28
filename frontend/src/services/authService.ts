// Typed frontend API service modules for clean separation of concerns.
import { apiClient } from "./api";
import { UserProfile } from "../types";

export const authService = {
  login: (email: string, password: string, otp_code = "") =>
    apiClient.post("/auth/login/", { email, password, otp_code }),
  register: (payload: Record<string, string>) =>
    apiClient.post("/auth/register/", payload),
  logout: (refresh: string | null) =>
    apiClient.post("/auth/logout/", { refresh }),
  me: () => apiClient.get<UserProfile>("/auth/me/"),
  updateProfile: (payload: Partial<UserProfile>) =>
    apiClient.patch<UserProfile>("/auth/me/", payload),
  changePassword: (payload: Record<string, string>) =>
    apiClient.post("/auth/change-password/", payload),
  requestPasswordReset: (email: string) =>
    apiClient.post("/auth/password-reset/", { email }),
  confirmPasswordReset: (payload: Record<string, string>) =>
    apiClient.post("/auth/password-reset/confirm/", payload),
  setupMFA: () => apiClient.post("/auth/mfa/setup/"),
  verifyMFA: (otp_code: string) => apiClient.post("/auth/mfa/verify/", { otp_code }),
  disableMFA: (password: string) => apiClient.post("/auth/mfa/disable/", { password }),
  loginHistory: () => apiClient.get("/auth/login-history/"),
};
