import React, { useEffect, useState } from "react";
import { ErrorAlert, LoadingState, RiskBadge, SuccessAlert } from "../components/CommonUI";
import { useAuth } from "../context/AuthContext";
import { apiClient, extractApiError } from "../services/api";

export const RiskMonitoringPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canReview = hasRole("super_admin", "doctor");

  const [records, setRecords] = useState<any[]>([]);
  const [summary, setSummary] = useState<any>(null);
  const [riskFilter, setRiskFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const params: Record<string, string> = {};
      if (riskFilter) params.risk_level = riskFilter;
      const [recRes, sumRes] = await Promise.all([
        apiClient.get("/risk-monitoring/", { params }),
        apiClient.get("/risk-monitoring/summary/"),
      ]);
      setRecords(recRes.data.results || []);
      setSummary(sumRes.data);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [riskFilter]);

  const handleMarkReviewed = async (id: string) => {
    try {
      await apiClient.post(`/risk-monitoring/${id}/mark-reviewed/`, {
        notes: "Reviewed by clinician in Risk Monitoring console.",
      });
      setSuccess("Risk record marked as reviewed.");
      loadData();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading) return <LoadingState message="Loading risk monitoring segments..." />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Risk Monitoring & Segmentation</h1>
          <p className="page-description">Monitor patient risk tiers and prioritize clinical reviews</p>
        </div>
        <select
          className="form-control"
          style={{ width: "200px" }}
          value={riskFilter}
          onChange={(e) => setRiskFilter(e.target.value)}
          aria-label="Filter by Risk Level"
        >
          <option value="">All Risk Levels</option>
          <option value="CRITICAL">Critical</option>
          <option value="HIGH">High</option>
          <option value="MODERATE">Moderate</option>
          <option value="LOW">Low</option>
        </select>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label">Total Monitored Assessments</div>
          <div className="kpi-value">{summary?.total_records ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Pending Clinician Review</div>
          <div className="kpi-value" style={{ color: "var(--warning)" }}>
            {summary?.pending_reviews ?? 0}
          </div>
        </div>
      </div>

      <div className="card">
        <div className="table-responsive">
          <table className="table">
            <thead>
              <tr>
                <th>Patient</th>
                <th>Disease</th>
                <th>Risk Level</th>
                <th>Score</th>
                <th>Review Status</th>
                <th>Recorded</th>
                {canReview && <th>Actions</th>}
              </tr>
            </thead>
            <tbody>
              {records.map((rec) => (
                <tr key={rec.id}>
                  <td><strong>{rec.patient_code}</strong> — {rec.patient_name}</td>
                  <td>{rec.disease_type}</td>
                  <td><RiskBadge level={rec.risk_level} /></td>
                  <td>{(rec.risk_score * 100).toFixed(1)}%</td>
                  <td>
                    <span className={`badge ${rec.requires_review ? "badge-warning" : "badge-success"}`}>
                      {rec.requires_review ? "Needs Review" : "Reviewed"}
                    </span>
                  </td>
                  <td>{new Date(rec.recorded_at).toLocaleDateString()}</td>
                  {canReview && (
                    <td>
                      {rec.requires_review && (
                        <button
                          type="button"
                          className="btn btn-sm btn-primary"
                          onClick={() => handleMarkReviewed(rec.id)}
                        >
                          Mark Reviewed
                        </button>
                      )}
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
