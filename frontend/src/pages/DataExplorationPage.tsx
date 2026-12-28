import React, { useEffect, useState } from "react";
import { EmptyState, ErrorAlert, LoadingState, SuccessAlert } from "../components/CommonUI";
import { apiClient, extractApiError } from "../services/api";

export const DataExplorationPage: React.FC = () => {
  const [datasets, setDatasets] = useState<any[]>([]);
  const [jobs, setJobs] = useState<any[]>([]);
  const [selectedJob, setSelectedJob] = useState<any>(null);
  const [previewData, setPreviewData] = useState<any>(null);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [dsRes, jobRes] = await Promise.all([
        apiClient.get("/datasets/"),
        apiClient.get("/eda/jobs/"),
      ]);
      setDatasets(dsRes.data.results || []);
      const jobList = jobRes.data.results || [];
      setJobs(jobList);
      if (jobList.length > 0 && !selectedJob) {
        setSelectedJob(jobList[0]);
      }
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setError("Please select a CSV file.");
      return;
    }
    setError(null);
    setSuccess(null);
    const formData = new FormData();
    formData.append("name", name || file.name);
    formData.append("description", description);
    formData.append("file", file);
    try {
      await apiClient.post("/datasets/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setSuccess("Dataset uploaded and validated.");
      setName("");
      setDescription("");
      setFile(null);
      loadAll();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleValidateDataset = async (id: string) => {
    try {
      await apiClient.post(`/datasets/${id}/validate/`);
      setSuccess("Dataset re-validated.");
      loadAll();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handlePreviewDataset = async (id: string) => {
    try {
      const res = await apiClient.get(`/datasets/${id}/preview/`);
      setPreviewData(res.data);
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleRunEDA = async (datasetId: string) => {
    setRunning(true);
    setError(null);
    try {
      const res = await apiClient.post("/eda/jobs/", {
        dataset: datasetId,
        job_type: "FULL_EDA",
      });
      setSelectedJob(res.data);
      setSuccess("Exploratory data analysis completed.");
      loadAll();
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setRunning(false);
    }
  };

  const handleDownloadEDA = async (jobId: string) => {
    try {
      const res = await apiClient.get(`/eda/jobs/${jobId}/download/`, { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `eda_report_${jobId}.csv`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading) return <LoadingState message="Loading datasets and EDA workspace..." />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Exploratory Data Analysis (EDA)</h1>
          <p className="page-description">
            Upload de-identified CSV datasets, audit data quality, and compute descriptive statistics
          </p>
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      <form onSubmit={handleUpload} className="card">
        <h2 className="card-title" style={{ marginBottom: "12px" }}>Upload CSV Dataset</h2>
        <div className="form-grid" style={{ alignItems: "end" }}>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label" htmlFor="ds-name">Dataset Name</label>
            <input
              id="ds-name"
              className="form-control"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. Diabetes Cohort 2026"
            />
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label" htmlFor="ds-desc">Description</label>
            <input
              id="ds-desc"
              className="form-control"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="De-identified clinical dataset"
            />
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label" htmlFor="ds-file">CSV File</label>
            <input
              id="ds-file"
              type="file"
              accept=".csv"
              className="form-control"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
            />
          </div>
          <button type="submit" className="btn btn-primary">Upload Dataset</button>
        </div>
      </form>

      <div className="card">
        <h2 className="card-title" style={{ marginBottom: "12px" }}>Uploaded Datasets ({datasets.length})</h2>
        {datasets.length === 0 ? (
          <EmptyState
            title="No Datasets Uploaded"
            description="Upload a CSV dataset above to run validation and exploratory analysis."
          />
        ) : (
          <div className="table-responsive">
            <table className="table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Rows</th>
                  <th>Columns</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {datasets.map((ds) => (
                  <tr key={ds.id}>
                    <td><strong>{ds.name}</strong></td>
                    <td>{ds.row_count}</td>
                    <td>{ds.column_count}</td>
                    <td>
                      <span className={`badge ${ds.is_validated ? "badge-success" : "badge-danger"}`}>
                        {ds.status}
                      </span>
                    </td>
                    <td style={{ display: "flex", gap: "6px", flexWrap: "wrap" }}>
                      <button
                        type="button"
                        className="btn btn-sm btn-secondary"
                        onClick={() => handleValidateDataset(ds.id)}
                      >
                        Validate Dataset
                      </button>
                      <button
                        type="button"
                        className="btn btn-sm btn-secondary"
                        onClick={() => handlePreviewDataset(ds.id)}
                      >
                        Preview
                      </button>
                      <button
                        type="button"
                        className="btn btn-sm btn-primary"
                        disabled={running || !ds.is_validated}
                        onClick={() => handleRunEDA(ds.id)}
                      >
                        Run Analysis
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {previewData && (
        <div className="card">
          <div className="card-header">
            <h2 className="card-title">Dataset Preview (First 25 Rows)</h2>
            <button type="button" className="btn btn-sm btn-secondary" onClick={() => setPreviewData(null)}>
              Close Preview
            </button>
          </div>
          <div className="table-responsive">
            <table className="table">
              <thead>
                <tr>
                  {previewData.columns.map((c: string) => (
                    <th key={c}>{c}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {previewData.rows.slice(0, 10).map((r: any, idx: number) => (
                  <tr key={idx}>
                    {previewData.columns.map((c: string) => (
                      <td key={c}>{String(r[c] ?? "")}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {selectedJob?.result && (
        <div className="card">
          <div className="card-header">
            <div>
              <h2 className="card-title">EDA Results — {selectedJob.dataset_name}</h2>
              <p style={{ fontSize: "0.85rem", color: "var(--text-secondary)" }}>
                Data Quality Score: <strong>{selectedJob.result.data_quality_score}%</strong> •
                Duplicate Rows: <strong>{selectedJob.result.duplicate_count}</strong>
              </p>
            </div>
            <button
              type="button"
              className="btn btn-primary btn-sm"
              onClick={() => handleDownloadEDA(selectedJob.id)}
            >
              Download EDA Report (CSV)
            </button>
          </div>

          <div className="table-responsive">
            <table className="table">
              <thead>
                <tr>
                  <th>Feature</th>
                  <th>Mean</th>
                  <th>Median</th>
                  <th>Std Dev</th>
                  <th>Min</th>
                  <th>Max</th>
                  <th>P25 / P75 / P95</th>
                  <th>Missing %</th>
                  <th>Outliers</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(selectedJob.result.summary_stats || {}).map(([col, st]: [string, any]) => (
                  <tr key={col}>
                    <td><strong>{col}</strong></td>
                    <td>{st.mean ?? "—"}</td>
                    <td>{st.median ?? "—"}</td>
                    <td>{st.std ?? "—"}</td>
                    <td>{st.min ?? "—"}</td>
                    <td>{st.max ?? "—"}</td>
                    <td>{st.p25} / {st.p75} / {st.p95}</td>
                    <td>{selectedJob.result.missing_values?.[col]?.percentage ?? 0}%</td>
                    <td>{selectedJob.result.outliers?.[col]?.count ?? 0}</td>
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
