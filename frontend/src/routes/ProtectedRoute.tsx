import React from "react";
import { Navigate } from "react-router-dom";
import { LoadingState } from "../components/CommonUI";
import { useAuth } from "../context/AuthContext";
import { RoleCode } from "../types";

export const ProtectedRoute: React.FC<{
  children: React.ReactNode;
  allowedRoles?: RoleCode[];
}> = ({ children, allowedRoles }) => {
  const { isAuthenticated, loading, hasRole } = useAuth();

  if (loading) {
    return <LoadingState message="Verifying session..." />;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && allowedRoles.length > 0 && !hasRole(...allowedRoles)) {
    return <Navigate to="/access-denied" replace />;
  }

  return <>{children}</>;
};
