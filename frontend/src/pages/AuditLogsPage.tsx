import React, { useEffect, useState } from "react";
import { ErrorAlert, LoadingState, PaginationBar } from "../components/CommonUI";
import { apiClient, extractApiError } from "../services/api";

export const AuditLogsPage: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const [outcome, setOutcome] = useState("");
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadLogs = async (targetPage = page) => {
    setLoading(true);
    try {
      const params: Record<string, string | number> = { page: targetPage };
      if (search.trim()) params.search = search.trim();
      if (outcome) params.outcome = outcome;
      const res = await apiClient.get("/audit-logs/", { params });
      setLogs(res.data.results || []);
      setPage(res.data.current_page || 1);
      setTotalPages(res.data.total_pages || 1);
      setTotalCount(res.data.count || 0);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLogs(1);
  }, [outcome]);

  const handleExport = async () => {
    try {
      const res = await apiClient.get("/audit-logs/export/", { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", "audit_logs.csv");
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading && logs.length === 0) return <LoadingState message="Loading immutable audit logs..." />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Audit Logs & Security Monitoring</h1>
          <p className="page-description">Immutable record of authentication, data access, and administrative actions</p>
        </div>
        <button type="button" className="btn btn-primary" onClick={handleExport}>
          Export Audit CSV
        </button>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />

      <div className="card">
        <div className="form-grid" style={{ alignItems: "end", marginBottom: "14px" }}>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Search</label>
            <input
              className="form-control"
              placeholder="User email, action, resource..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Outcome</label>
            <select
              className="form-control"
              value={outcome}
              onChange={(e) => setOutcome(e.target.value)}
            >
              <option value="">All Outcomes</option>
              <option value="SUCCESS">Success</option>
              <option value="FAILURE">Failure</option>
              <option value="DENIED">Denied</option>
            </select>
          </div>
          <button type="button" className="btn btn-secondary" onClick={() => loadLogs(1)}>
            View Audit Logs
          </button>
        </div>

        <div className="table-responsive">
          <table className="table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>User</th>
                <th>Action</th>
                <th>Resource</th>
                <th>Outcome</th>
                <th>IP Address</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={log.id}>
                  <td>{new Date(log.timestamp).toLocaleString()}</td>
                  <td>{log.user_email || "anonymous"}</td>
                  <td><strong>{log.action}</strong></td>
                  <td>{log.resource_type} {log.resource_id ? `(${log.resource_id.slice(0, 8)})` : ""}</td>
                  <td>
                    <span className={`badge ${log.outcome === "SUCCESS" ? "badge-success" : "badge-danger"}`}>
                      {log.outcome}
                    </span>
                  </td>
                  <td>{log.ip_address || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <PaginationBar
          currentPage={page}
          totalPages={totalPages}
          totalCount={totalCount}
          onPageChange={(next) => loadLogs(next)}
        />
      </div>
    </div>
  );
};
