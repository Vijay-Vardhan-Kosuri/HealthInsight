import axios, { AxiosError } from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("hi_access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as typeof error.config & { _retry?: boolean };
    if (error.response?.status === 401 && originalRequest && !originalRequest._retry) {
      const refreshToken = localStorage.getItem("hi_refresh_token");
      if (refreshToken && !originalRequest.url?.includes("/auth/login/")) {
        originalRequest._retry = true;
        try {
          const res = await axios.post(`${API_BASE_URL}/auth/refresh/`, {
            refresh: refreshToken,
          });
          localStorage.setItem("hi_access_token", res.data.access);
          if (originalRequest.headers) {
            originalRequest.headers.Authorization = `Bearer ${res.data.access}`;
          }
          return apiClient(originalRequest);
        } catch {
          localStorage.removeItem("hi_access_token");
          localStorage.removeItem("hi_refresh_token");
        }
      }
    }
    return Promise.reject(error);
  }
);

export function extractApiError(err: unknown): string {
  if (axios.isAxiosError(err)) {
    const data = err.response?.data as {
      error?: { message?: string; details?: Record<string, unknown> };
      detail?: string;
    };
    if (data?.error?.message) {
      if (data.error.details && typeof data.error.details === "object") {
        const firstKey = Object.keys(data.error.details)[0];
        if (firstKey) {
          return `${data.error.message} (${firstKey}: ${String(data.error.details[firstKey])})`;
        }
      }
      return data.error.message;
    }
    if (data?.detail) return data.detail;
    return err.message || "Request failed";
  }
  return err instanceof Error ? err.message : "An unexpected error occurred.";
}
