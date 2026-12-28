import React, { useEffect, useState } from "react";
import { ErrorAlert, LoadingState, SuccessAlert } from "../components/CommonUI";
import { apiClient, extractApiError } from "../services/api";

export const SettingsPage: React.FC = () => {
  const [overview, setOverview] = useState<any>(null);
  const [settingsList, setSettingsList] = useState<any[]>([]);
  const [newKey, setNewKey] = useState("");
  const [newValue, setNewValue] = useState('{"enabled": true}');
  const [newCategory, setNewCategory] = useState("GENERAL");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const [ovRes, setRes] = await Promise.all([
        apiClient.get("/settings/system-overview/"),
        apiClient.get("/settings/"),
      ]);
      setOverview(ovRes.data);
      setSettingsList(setRes.data.results || []);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSaveSetting = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      const parsedVal = JSON.parse(newValue);
      await apiClient.post("/settings/", {
        key: newKey.trim(),
        value: parsedVal,
        category: newCategory,
      });
      setSuccess(`Saved setting '${newKey}'.`);
      setNewKey("");
      loadData();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading) return <LoadingState message="Loading system administration settings..." />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">System Administration & Settings</h1>
          <p className="page-description">Monitor database status, platform metrics, and retention policies</p>
        </div>
        <button type="button" className="btn btn-secondary" onClick={loadData}>
          Refresh Status
        </button>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      {overview && (
        <div className="kpi-grid">
          <div className="kpi-card">
            <div className="kpi-label">Database Status</div>
            <div className="kpi-value" style={{ fontSize: "1.2rem", color: "var(--success)" }}>
              {overview.database_status} ({overview.database_engine})
            </div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">Active Users</div>
            <div className="kpi-value">{overview.users?.active} / {overview.users?.total}</div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">Production ML Models</div>
            <div className="kpi-value">{overview.production_models} / {overview.ml_versions_total}</div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">Audit Log Records</div>
            <div className="kpi-value">{overview.audit_logs_total}</div>
          </div>
        </div>
      )}

      <form onSubmit={handleSaveSetting} className="card">
        <h2 className="card-title" style={{ marginBottom: "12px" }}>Add Application Setting</h2>
        <div className="form-grid" style={{ alignItems: "end" }}>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Setting Key</label>
            <input
              className="form-control"
              value={newKey}
              onChange={(e) => setNewKey(e.target.value)}
              placeholder="backup_schedule_cron"
              required
            />
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Category</label>
            <select
              className="form-control"
              value={newCategory}
              onChange={(e) => setNewCategory(e.target.value)}
            >
              <option value="GENERAL">General</option>
              <option value="COMPLIANCE">Compliance</option>
              <option value="CLINICAL_SAFETY">Clinical Safety</option>
              <option value="BACKUP">Backup & Retention</option>
            </select>
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">JSON Value</label>
            <input
              className="form-control"
              value={newValue}
              onChange={(e) => setNewValue(e.target.value)}
              required
            />
          </div>
          <button type="submit" className="btn btn-primary">Save Settings</button>
        </div>
      </form>

      <div className="card">
        <h2 className="card-title" style={{ marginBottom: "12px" }}>Configured Settings</h2>
        <div className="table-responsive">
          <table className="table">
            <thead>
              <tr>
                <th>Key</th>
                <th>Category</th>
                <th>Value</th>
                <th>Description</th>
              </tr>
            </thead>
            <tbody>
              {settingsList.map((s) => (
                <tr key={s.id}>
                  <td><strong>{s.key}</strong></td>
                  <td><span className="badge badge-neutral">{s.category}</span></td>
                  <td><code>{JSON.stringify(s.value)}</code></td>
                  <td>{s.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
