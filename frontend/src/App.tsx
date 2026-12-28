import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { AppLayout } from "./layouts/AppLayout";
import { ProtectedRoute } from "./routes/ProtectedRoute";
import { AccessDeniedPage } from "./pages/AccessDeniedPage";
import { AuditLogsPage } from "./pages/AuditLogsPage";
import { DashboardPage } from "./pages/DashboardPage";
import { DataExplorationPage } from "./pages/DataExplorationPage";
import { ForgotPasswordPage } from "./pages/ForgotPasswordPage";
import { HealthcareAnalyticsPage } from "./pages/HealthcareAnalyticsPage";
import { LoginPage } from "./pages/LoginPage";
import { MedicalHistoryPage } from "./pages/MedicalHistoryPage";
import { ModelPerformancePage } from "./pages/ModelPerformancePage";
import { NotFoundPage } from "./pages/NotFoundPage";
import { NotificationsPage } from "./pages/NotificationsPage";
import { PatientDetailsPage } from "./pages/PatientDetailsPage";
import { PatientDirectoryPage } from "./pages/PatientDirectoryPage";
import { PatientRegistrationPage } from "./pages/PatientRegistrationPage";
import { ProfilePage } from "./pages/ProfilePage";
import { RegisterPage } from "./pages/RegisterPage";
import { ReportsPage } from "./pages/ReportsPage";
import { RiskMonitoringPage } from "./pages/RiskMonitoringPage";
import { RiskPredictionPage } from "./pages/RiskPredictionPage";
import { RoleManagementPage } from "./pages/RoleManagementPage";
import { SettingsPage } from "./pages/SettingsPage";
import { UserManagementPage } from "./pages/UserManagementPage";

export const App: React.FC = () => (
  <AuthProvider>
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/access-denied" element={<AccessDeniedPage />} />

        <Route
          path="/"
          element={
            <ProtectedRoute>
              <AppLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<DashboardPage />} />

          <Route
            path="patients"
            element={
              <ProtectedRoute allowedRoles={["super_admin", "hospital_admin", "doctor"]}>
                <PatientDirectoryPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="patients/new"
            element={
              <ProtectedRoute allowedRoles={["super_admin", "hospital_admin", "doctor"]}>
                <PatientRegistrationPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="patients/:id"
            element={
              <ProtectedRoute allowedRoles={["super_admin", "hospital_admin", "doctor", "patient"]}>
                <PatientDetailsPage />
              </ProtectedRoute>
            }
          />
          <Route path="medical-history" element={<MedicalHistoryPage />} />

          <Route
            path="analytics"
            element={
              <ProtectedRoute allowedRoles={["super_admin", "hospital_admin", "doctor", "data_analyst"]}>
                <HealthcareAnalyticsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="data-exploration"
            element={
              <ProtectedRoute allowedRoles={["super_admin", "hospital_admin", "doctor", "data_analyst"]}>
                <DataExplorationPage />
              </ProtectedRoute>
            }
          />
          <Route path="risk-prediction" element={<RiskPredictionPage />} />
          <Route
            path="risk-monitoring"
            element={
              <ProtectedRoute allowedRoles={["super_admin", "hospital_admin", "doctor", "data_analyst"]}>
                <RiskMonitoringPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="model-performance"
            element={
              <ProtectedRoute allowedRoles={["super_admin", "hospital_admin", "doctor", "data_analyst"]}>
                <ModelPerformancePage />
              </ProtectedRoute>
            }
          />
          <Route path="reports" element={<ReportsPage />} />
          <Route path="notifications" element={<NotificationsPage />} />
          <Route
            path="users"
            element={
              <ProtectedRoute allowedRoles={["super_admin", "hospital_admin"]}>
                <UserManagementPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="roles"
            element={
              <ProtectedRoute allowedRoles={["super_admin", "hospital_admin"]}>
                <RoleManagementPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="audit-logs"
            element={
              <ProtectedRoute allowedRoles={["super_admin", "hospital_admin"]}>
                <AuditLogsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="settings"
            element={
              <ProtectedRoute allowedRoles={["super_admin"]}>
                <SettingsPage />
              </ProtectedRoute>
            }
          />
          <Route path="profile" element={<ProfilePage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  </AuthProvider>
);

export default App;
