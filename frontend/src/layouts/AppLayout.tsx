import React, { useEffect, useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  Activity,
  BarChart3,
  Bell,
  ClipboardList,
  Database,
  FileText,
  LayoutDashboard,
  Lock,
  LogOut,
  Menu,
  Settings,
  ShieldAlert,
  TrendingUp,
  UserCheck,
  UserPlus,
  Users,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { apiClient } from "../services/api";

export const AppLayout: React.FC = () => {
  const { user, logout, hasRole } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    let active = true;
    const fetchUnread = async () => {
      try {
        const res = await apiClient.get<{ unread_count: number }>("/notifications/unread-count/");
        if (active) setUnreadCount(res.data.unread_count);
      } catch {
        // ignore transient error
      }
    };
    fetchUnread();
    const timer = setInterval(fetchUnread, 30000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const isStaff = hasRole("super_admin", "hospital_admin", "doctor");
  const isAnalystOrStaff = hasRole("super_admin", "hospital_admin", "doctor", "data_analyst");
  const isAdmin = hasRole("super_admin", "hospital_admin");
  const isSuperAdmin = hasRole("super_admin");
  const isPatientOnly = hasRole("patient") && !isAnalystOrStaff;

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? "open" : ""}`}>
        <div className="sidebar-header">
          <div className="sidebar-brand">HealthInsight</div>
          <div className="sidebar-subtitle">Clinical Analytics & Risk Platform</div>
        </div>
        <nav className="sidebar-nav" aria-label="Main Navigation">
          <div className="nav-section-label">Overview</div>
          <NavLink to="/dashboard" className="nav-item" onClick={() => setSidebarOpen(false)}>
            <LayoutDashboard size={17} /> Dashboard
          </NavLink>

          {!isPatientOnly && isStaff && (
            <>
              <div className="nav-section-label">Patient Care</div>
              <NavLink to="/patients" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <Users size={17} /> Patient Directory
              </NavLink>
              <NavLink to="/patients/new" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <UserPlus size={17} /> Patient Registration
              </NavLink>
              <NavLink to="/medical-history" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <ClipboardList size={17} /> Medical History
              </NavLink>
            </>
          )}

          {isPatientOnly && (
            <>
              <div className="nav-section-label">My Health</div>
              <NavLink to="/medical-history" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <ClipboardList size={17} /> My Medical History
              </NavLink>
              <NavLink to="/risk-prediction" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <Activity size={17} /> Approved Predictions
              </NavLink>
              <NavLink to="/reports" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <FileText size={17} /> My Reports
              </NavLink>
            </>
          )}

          {isAnalystOrStaff && (
            <>
              <div className="nav-section-label">Analytics & ML</div>
              <NavLink to="/analytics" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <BarChart3 size={17} /> Healthcare Analytics
              </NavLink>
              <NavLink to="/data-exploration" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <Database size={17} /> Data Exploration (EDA)
              </NavLink>
              <NavLink to="/risk-prediction" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <Activity size={17} /> Risk Prediction
              </NavLink>
              <NavLink to="/risk-monitoring" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <TrendingUp size={17} /> Risk Monitoring
              </NavLink>
              <NavLink to="/model-performance" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <ShieldAlert size={17} /> Model Performance
              </NavLink>
              <NavLink to="/reports" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <FileText size={17} /> Reports
              </NavLink>
            </>
          )}

          <div className="nav-section-label">Account & System</div>
          <NavLink to="/notifications" className="nav-item" onClick={() => setSidebarOpen(false)}>
            <Bell size={17} /> Notifications {unreadCount > 0 ? `(${unreadCount})` : ""}
          </NavLink>

          {isAdmin && (
            <>
              <NavLink to="/users" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <UserCheck size={17} /> User Management
              </NavLink>
              <NavLink to="/roles" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <Lock size={17} /> Role Management
              </NavLink>
              <NavLink to="/audit-logs" className="nav-item" onClick={() => setSidebarOpen(false)}>
                <FileText size={17} /> Audit Logs
              </NavLink>
            </>
          )}

          {isSuperAdmin && (
            <NavLink to="/settings" className="nav-item" onClick={() => setSidebarOpen(false)}>
              <Settings size={17} /> System Settings
            </NavLink>
          )}

          <NavLink to="/profile" className="nav-item" onClick={() => setSidebarOpen(false)}>
            <Users size={17} /> My Profile
          </NavLink>
        </nav>
      </aside>

      <div className="main-wrapper">
        <header className="topbar">
          <div className="topbar-left">
            <button
              type="button"
              className="mobile-menu-btn"
              onClick={() => setSidebarOpen((prev) => !prev)}
              aria-label="Toggle Navigation"
            >
              <Menu size={18} />
            </button>
            <div>
              <strong style={{ fontSize: "0.95rem" }}>
                {user?.organization_name || "HealthInsight Platform"}
              </strong>
              <span className="badge badge-info" style={{ marginLeft: "10px" }}>
                {user?.roles.join(", ") || "user"}
              </span>
            </div>
          </div>
          <div className="topbar-right">
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => navigate("/notifications")}
            >
              <Bell size={15} />
              <span>Notifications ({unreadCount})</span>
            </button>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => navigate("/profile")}
            >
              {user?.full_name || user?.email}
            </button>
            <button
              type="button"
              className="btn btn-danger btn-sm"
              onClick={handleLogout}
            >
              <LogOut size={15} /> Logout
            </button>
          </div>
        </header>

        <main className="main-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
