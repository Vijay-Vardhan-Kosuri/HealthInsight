import React, { useEffect, useState } from "react";
import { EmptyState, ErrorAlert, LoadingState, SuccessAlert } from "../components/CommonUI";
import { apiClient, extractApiError } from "../services/api";
import { NotificationItem } from "../types";

export const NotificationsPage: React.FC = () => {
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadNotifications = async () => {
    setLoading(true);
    try {
      const params: Record<string, string> = {};
      if (statusFilter) params.status = statusFilter;
      const res = await apiClient.get("/notifications/", { params });
      setNotifications(res.data.results || []);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadNotifications();
  }, [statusFilter]);

  const handleMarkRead = async (id: string) => {
    try {
      await apiClient.post(`/notifications/${id}/mark-read/`);
      loadNotifications();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleArchive = async (id: string) => {
    try {
      await apiClient.post(`/notifications/${id}/archive/`);
      loadNotifications();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await apiClient.delete(`/notifications/${id}/`);
      setSuccess("Notification deleted.");
      loadNotifications();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleMarkAllRead = async () => {
    try {
      await apiClient.post("/notifications/mark-all-read/");
      setSuccess("All notifications marked as read.");
      loadNotifications();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading) return <LoadingState message="Loading notifications..." />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Notifications</h1>
          <p className="page-description">Clinical, report, task, and security alerts</p>
        </div>
        <div style={{ display: "flex", gap: "8px" }}>
          <select
            className="form-control"
            style={{ width: "160px" }}
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            aria-label="Filter Notifications"
          >
            <option value="">All Statuses</option>
            <option value="UNREAD">Unread</option>
            <option value="READ">Read</option>
            <option value="ARCHIVED">Archived</option>
          </select>
          <button type="button" className="btn btn-primary" onClick={handleMarkAllRead}>
            Mark All Read
          </button>
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      {notifications.length === 0 ? (
        <EmptyState title="No Notifications" description="You have no notifications matching this filter." />
      ) : (
        <div className="card">
          {notifications.map((n) => (
            <div
              key={n.id}
              style={{
                padding: "12px 0",
                borderBottom: "1px solid var(--border-color)",
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: "12px",
                flexWrap: "wrap",
              }}
            >
              <div>
                <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
                  <strong>{n.title}</strong>
                  <span className={`badge ${n.status === "UNREAD" ? "badge-info" : "badge-neutral"}`}>
                    {n.status}
                  </span>
                  <span className="badge badge-neutral">{n.category}</span>
                </div>
                <p style={{ fontSize: "0.875rem", color: "var(--text-secondary)", marginTop: "4px" }}>
                  {n.message}
                </p>
              </div>
              <div style={{ display: "flex", gap: "6px" }}>
                {n.status === "UNREAD" && (
                  <button type="button" className="btn btn-sm btn-primary" onClick={() => handleMarkRead(n.id)}>
                    Mark as Read
                  </button>
                )}
                {n.status !== "ARCHIVED" && (
                  <button type="button" className="btn btn-sm btn-secondary" onClick={() => handleArchive(n.id)}>
                    Archive
                  </button>
                )}
                <button type="button" className="btn btn-sm btn-danger" onClick={() => handleDelete(n.id)}>
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
