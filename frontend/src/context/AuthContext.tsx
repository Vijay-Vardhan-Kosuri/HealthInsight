import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiClient } from "../services/api";
import { RoleCode, UserProfile } from "../types";

interface AuthContextValue {
  user: UserProfile | null;
  loading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string, otpCode?: string) => Promise<{ mfaRequired?: boolean }>;
  logout: () => Promise<void>;
  refreshProfile: () => Promise<void>;
  hasRole: (...roles: RoleCode[]) => boolean;
  hasPermission: (perm: string) => boolean;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  const refreshProfile = useCallback(async () => {
    const token = localStorage.getItem("hi_access_token");
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const res = await apiClient.get<UserProfile>("/auth/me/");
      setUser(res.data);
    } catch {
      localStorage.removeItem("hi_access_token");
      localStorage.removeItem("hi_refresh_token");
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshProfile();
  }, [refreshProfile]);

  const login = async (email: string, password: string, otpCode?: string) => {
    const res = await apiClient.post("/auth/login/", {
      email,
      password,
      otp_code: otpCode || "",
    });
    if (res.data.mfa_required) {
      return { mfaRequired: true };
    }
    localStorage.setItem("hi_access_token", res.data.access);
    localStorage.setItem("hi_refresh_token", res.data.refresh);
    setUser(res.data.user);
    return { mfaRequired: false };
  };

  const logout = async () => {
    const refresh = localStorage.getItem("hi_refresh_token");
    try {
      await apiClient.post("/auth/logout/", { refresh });
    } catch {
      // ignore network errors during logout
    } finally {
      localStorage.removeItem("hi_access_token");
      localStorage.removeItem("hi_refresh_token");
      setUser(null);
    }
  };

  const hasRole = (...roles: RoleCode[]) => {
    if (!user) return false;
    return roles.some((r) => user.roles.includes(r));
  };

  const hasPermission = (perm: string) => {
    if (!user) return false;
    if (user.roles.includes("super_admin")) return true;
    return user.permissions.includes(perm);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        login,
        logout,
        refreshProfile,
        hasRole,
        hasPermission,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside an AuthProvider");
  }
  return ctx;
}
