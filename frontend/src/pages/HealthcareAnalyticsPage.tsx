import React, { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ErrorAlert, LoadingState } from "../components/CommonUI";
import { apiClient, extractApiError } from "../services/api";

export const HealthcareAnalyticsPage: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [departments, setDepartments] = useState<any[]>([]);
  const [conditions, setConditions] = useState<any[]>([]);
  const [filters, setFilters] = useState({
    start_date: "",
    end_date: "",
    department: "",
    condition: "",
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadAnalytics = async (activeFilters = filters) => {
    setLoading(true);
    setError(null);
    try {
      const params: Record<string, string> = {};
      if (activeFilters.start_date) params.start_date = activeFilters.start_date;
      if (activeFilters.end_date) params.end_date = activeFilters.end_date;
      if (activeFilters.department) params.department = activeFilters.department;
      if (activeFilters.condition) params.condition = activeFilters.condition;
      const res = await apiClient.get("/analytics/dashboard/", { params });
      setData(res.data);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const init = async () => {
      try {
        const [deptRes, condRes] = await Promise.all([
          apiClient.get("/organizations/departments/"),
          apiClient.get("/medical-history/conditions-catalog/"),
        ]);
        const deptData = deptRes.data?.results ?? deptRes.data;
        const condData = condRes.data?.results ?? condRes.data;
        setDepartments(Array.isArray(deptData) ? deptData : []);
        setConditions(Array.isArray(condData) ? condData : []);
      } catch {
        // ignore
      }
      loadAnalytics();
    };
    init();
  }, []);

  const handleReset = () => {
    const empty = { start_date: "", end_date: "", department: "", condition: "" };
    setFilters(empty);
    loadAnalytics(empty);
  };

  const handleExportCSV = async () => {
    try {
      const params: Record<string, string> = {};
      if (filters.start_date) params.start_date = filters.start_date;
      if (filters.end_date) params.end_date = filters.end_date;
      if (filters.department) params.department = filters.department;
      if (filters.condition) params.condition = filters.condition;
      const res = await apiClient.get("/analytics/export/", {
        params,
        responseType: "blob",
      });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", "healthinsight_analytics.csv");
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading && !data) return <LoadingState message="Computing healthcare analytics..." />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Healthcare Analytics</h1>
          <p className="page-description">
            Interactive population health distributions, correlations, and prevalence trends
          </p>
        </div>
        <div style={{ display: "flex", gap: "8px" }}>
          <button type="button" className="btn btn-secondary" onClick={() => loadAnalytics()}>
            Refresh Data
          </button>
          <button type="button" className="btn btn-primary" onClick={handleExportCSV}>
            Export CSV
          </button>
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />

      <div className="card">
        <div className="form-grid" style={{ alignItems: "end" }}>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Start Date</label>
            <input
              type="date"
              className="form-control"
              value={filters.start_date}
              onChange={(e) => setFilters({ ...filters, start_date: e.target.value })}
            />
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">End Date</label>
            <input
              type="date"
              className="form-control"
              value={filters.end_date}
              onChange={(e) => setFilters({ ...filters, end_date: e.target.value })}
            />
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Department</label>
            <select
              className="form-control"
              value={filters.department}
              onChange={(e) => setFilters({ ...filters, department: e.target.value })}
            >
              <option value="">All Departments</option>
              {departments.map((d) => (
                <option key={d.id} value={d.id}>{d.name}</option>
              ))}
            </select>
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Condition</label>
            <select
              className="form-control"
              value={filters.condition}
              onChange={(e) => setFilters({ ...filters, condition: e.target.value })}
            >
              <option value="">All Conditions</option>
              {conditions.map((c) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
          </div>
          <div style={{ display: "flex", gap: "8px" }}>
            <button type="button" className="btn btn-primary" onClick={() => loadAnalytics()}>
              Apply Filters
            </button>
            <button type="button" className="btn btn-secondary" onClick={handleReset}>
              Reset Filters
            </button>
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h2 className="card-title" style={{ marginBottom: "12px" }}>Blood Pressure Distribution</h2>
          <div style={{ width: "100%", height: 260 }}>
            <ResponsiveContainer>
              <BarChart data={data?.blood_pressure_distribution || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="category" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#0f62a5" name="Patients" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="card-title" style={{ marginBottom: "12px" }}>Cardiovascular Risk Distribution</h2>
          <div style={{ width: "100%", height: 260 }}>
            <ResponsiveContainer>
              <BarChart data={data?.cardiovascular_risk_distribution || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="risk_level" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#d97706" name="Assessments" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="card-title" style={{ marginBottom: "12px" }}>Monthly Patient Growth</h2>
          <div style={{ width: "100%", height: 260 }}>
            <ResponsiveContainer>
              <LineChart data={data?.monthly_patient_growth || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Line type="monotone" dataKey="registrations" stroke="#0e9f6e" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="card-title" style={{ marginBottom: "12px" }}>Clinical Indicator Correlation Matrix</h2>
          {data?.correlation_matrix?.length ? (
            <div className="table-responsive">
              <table className="table">
                <thead>
                  <tr>
                    <th>Feature</th>
                    {Object.keys(data.correlation_matrix[0])
                      .filter((k) => k !== "feature")
                      .map((col) => (
                        <th key={col}>{col}</th>
                      ))}
                  </tr>
                </thead>
                <tbody>
                  {data.correlation_matrix.map((row: any) => (
                    <tr key={row.feature}>
                      <td><strong>{row.feature}</strong></td>
                      {Object.keys(row)
                        .filter((k) => k !== "feature")
                        .map((col) => (
                          <td key={col}>{row[col]}</td>
                        ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p style={{ color: "var(--text-secondary)" }}>Insufficient numeric records for correlation.</p>
          )}
        </div>
      </div>
    </div>
  );
};
