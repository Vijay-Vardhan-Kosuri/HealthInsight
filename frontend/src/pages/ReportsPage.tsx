import React, { useEffect, useState } from "react";
import { EmptyState, ErrorAlert, LoadingState, SuccessAlert } from "../components/CommonUI";
import { useAuth } from "../context/AuthContext";
import { apiClient, extractApiError } from "../services/api";

export const ReportsPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canGenerate = hasRole("super_admin", "hospital_admin", "doctor", "data_analyst");
  const canDelete = hasRole("super_admin", "hospital_admin");

  const [reports, setReports] = useState<any[]>([]);
  const [reportType, setReportType] = useState("HEALTHCARE_ANALYTICS");
  const [exportFormat, setExportFormat] = useState("PDF");
  const [previewReport, setPreviewReport] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadReports = async () => {
    setLoading(true);
    try {
      const res = await apiClient.get("/reports/");
      setReports(res.data.results || []);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadReports();
  }, []);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setGenerating(true);
    setError(null);
    setSuccess(null);
    try {
      await apiClient.post("/reports/generate/", {
        report_type: reportType,
        export_format: exportFormat,
      });
      setSuccess(`Generated ${reportType} (${exportFormat}) report.`);
      loadReports();
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setGenerating(false);
    }
  };

  const handleDownload = async (report: any) => {
    try {
      const res = await apiClient.get(`/reports/${report.id}/download/`, {
        responseType: "blob",
      });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `${report.report_type.toLowerCase()}.${report.export_format.toLowerCase()}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handlePreview = async (id: string) => {
    try {
      const res = await apiClient.get(`/reports/${id}/preview/`);
      setPreviewReport(res.data);
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await apiClient.delete(`/reports/${id}/`);
      setSuccess("Report deleted.");
      loadReports();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading) return <LoadingState message="Loading reports..." />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Reports & Data Exports</h1>
          <p className="page-description">Generate, preview, and download PDF, CSV, and Excel reports</p>
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      {canGenerate && (
        <form onSubmit={handleGenerate} className="card">
          <h2 className="card-title" style={{ marginBottom: "12px" }}>Generate New Report</h2>
          <div className="form-grid" style={{ alignItems: "end" }}>
            <div className="form-group" style={{ marginBottom: 0 }}>
              <label className="form-label">Report Type</label>
              <select
                className="form-control"
                value={reportType}
                onChange={(e) => setReportType(e.target.value)}
              >
                <option value="HEALTHCARE_ANALYTICS">Healthcare Analytics Report</option>
                <option value="DISEASE_PREVALENCE">Disease Prevalence Report</option>
                <option value="ML_EVALUATION">ML Model Evaluation Report</option>
                <option value="DATA_QUALITY">Data Quality Report</option>
                <option value="RISK_DISTRIBUTION">Risk Distribution Report</option>
                <option value="MONTHLY_PERFORMANCE">Monthly Performance Report</option>
              </select>
            </div>
            <div className="form-group" style={{ marginBottom: 0 }}>
              <label className="form-label">Export Format</label>
              <select
                className="form-control"
                value={exportFormat}
                onChange={(e) => setExportFormat(e.target.value)}
              >
                <option value="PDF">PDF Document</option>
                <option value="CSV">CSV Spreadsheet</option>
                <option value="XLSX">Excel Workbook (XLSX)</option>
              </select>
            </div>
            <button type="submit" className="btn btn-primary" disabled={generating}>
              {generating ? "Generating..." : "Generate Report"}
            </button>
          </div>
        </form>
      )}

      {previewReport && (
        <div className="card">
          <div className="card-header">
            <h2 className="card-title">Report Preview: {previewReport.title}</h2>
            <button type="button" className="btn btn-sm btn-secondary" onClick={() => setPreviewReport(null)}>
              Close
            </button>
          </div>
          <pre style={{ background: "#f8fafc", padding: "12px", borderRadius: "6px", overflowX: "auto", fontSize: "0.8rem" }}>
            {JSON.stringify(previewReport.summary_payload, null, 2)}
          </pre>
        </div>
      )}

      {reports.length === 0 ? (
        <EmptyState title="No Reports Yet" description="Generate a report above to download PDF, CSV, or Excel files." />
      ) : (
        <div className="card">
          <div className="table-responsive">
            <table className="table">
              <thead>
                <tr>
                  <th>Title</th>
                  <th>Type</th>
                  <th>Format</th>
                  <th>Generated By</th>
                  <th>Created</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {reports.map((r) => (
                  <tr key={r.id}>
                    <td><strong>{r.title}</strong></td>
                    <td>{r.report_type}</td>
                    <td><span className="badge badge-info">{r.export_format}</span></td>
                    <td>{r.generated_by_name || "System"}</td>
                    <td>{new Date(r.created_at).toLocaleString()}</td>
                    <td style={{ display: "flex", gap: "6px" }}>
                      <button type="button" className="btn btn-sm btn-secondary" onClick={() => handlePreview(r.id)}>
                        Preview
                      </button>
                      <button type="button" className="btn btn-sm btn-primary" onClick={() => handleDownload(r)}>
                        Download Report
                      </button>
                      {canDelete && (
                        <button type="button" className="btn btn-sm btn-danger" onClick={() => handleDelete(r.id)}>
                          Delete
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
