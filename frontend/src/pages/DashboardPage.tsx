import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { EmptyState, ErrorAlert, LoadingState, RiskBadge } from "../components/CommonUI";
import { useAuth } from "../context/AuthContext";
import { apiClient, extractApiError } from "../services/api";

const CHART_COLORS = ["#0f62a5", "#0e9f6e", "#d97706", "#b91c1c", "#6366f1"];

export const DashboardPage: React.FC = () => {
  const { user, hasRole } = useAuth();
  const isPatientOnly =
    hasRole("patient") &&
    !hasRole("super_admin", "hospital_admin", "doctor", "data_analyst");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [analytics, setAnalytics] = useState<any>(null);
  const [patientHealth, setPatientHealth] = useState<any>(null);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      if (isPatientOnly) {
        const res = await apiClient.get("/analytics/my-health/");
        setPatientHealth(res.data);
      } else {
        const res = await apiClient.get("/analytics/dashboard/");
        setAnalytics(res.data);
      }
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [isPatientOnly]);

  if (loading) return <LoadingState message="Loading HealthInsight dashboard..." />;

  if (isPatientOnly) {
    const p = patientHealth?.patient;
    return (
      <div>
        <div className="page-header">
          <div>
            <h1 className="page-title">Welcome, {user?.full_name}</h1>
            <p className="page-description">Your personal health indicators and clinician-approved risk reports</p>
          </div>
          <button type="button" className="btn btn-secondary" onClick={loadData}>
            Refresh
          </button>
        </div>
        <ErrorAlert message={error} onDismiss={() => setError(null)} />
        {!p ? (
          <EmptyState
            title="No Patient Profile Linked"
            description="Your user account is not yet linked to a clinical patient record."
          />
        ) : (
          <>
            <div className="kpi-grid">
              <div className="kpi-card">
                <div className="kpi-label">Patient ID</div>
                <div className="kpi-value" style={{ fontSize: "1.25rem" }}>{p.patient_code}</div>
                <div className="kpi-sub">Status: {p.status}</div>
              </div>
              <div className="kpi-card">
                <div className="kpi-label">Blood Group</div>
                <div className="kpi-value">{p.blood_group}</div>
                <div className="kpi-sub">Age: {p.age} yrs</div>
              </div>
              <div className="kpi-card">
                <div className="kpi-label">BMI</div>
                <div className="kpi-value">{p.bmi ?? "N/A"}</div>
                <div className="kpi-sub">Body Mass Index</div>
              </div>
              <div className="kpi-card">
                <div className="kpi-label">Blood Pressure</div>
                <div className="kpi-value">{p.blood_pressure || "N/A"}</div>
                <div className="kpi-sub">Heart Rate: {p.heart_rate ?? "N/A"} bpm</div>
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <h2 className="card-title">Approved Risk Screening Reports</h2>
                <Link to="/medical-history" className="btn btn-sm btn-primary">
                  View Medical History
                </Link>
              </div>
              {patientHealth.approved_predictions.length === 0 ? (
                <p style={{ color: "var(--text-secondary)" }}>
                  No clinician-approved prediction reports are available yet.
                </p>
              ) : (
                <div className="table-responsive">
                  <table className="table">
                    <thead>
                      <tr>
                        <th>Condition</th>
                        <th>Risk Category</th>
                        <th>Probability</th>
                        <th>Date</th>
                      </tr>
                    </thead>
                    <tbody>
                      {patientHealth.approved_predictions.map((pred: any) => (
                        <tr key={pred.id}>
                          <td>{pred.disease_type}</td>
                          <td><RiskBadge level={pred.risk_category} /></td>
                          <td>{(pred.probability * 100).toFixed(1)}%</td>
                          <td>{new Date(pred.predicted_at).toLocaleDateString()}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </>
        )}
      </div>
    );
  }

  const kpis = analytics?.kpis || {};

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Healthcare Operations Dashboard</h1>
          <p className="page-description">
            Real-time patient demographics, clinical prevalence, and risk indicators
          </p>
        </div>
        <div style={{ display: "flex", gap: "10px" }}>
          <button type="button" className="btn btn-secondary" onClick={loadData}>
            Refresh Dashboard
          </button>
          {hasRole("super_admin", "hospital_admin", "doctor") && (
            <Link to="/patients/new" className="btn btn-primary">
              + Register Patient
            </Link>
          )}
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />

      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label">Total Patients</div>
          <div className="kpi-value">{kpis.total_patients ?? 0}</div>
          <div className="kpi-sub">Active: {kpis.active_patients ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">New Registrations (30d)</div>
          <div className="kpi-value">{kpis.new_registrations_30d ?? 0}</div>
          <div className="kpi-sub">Last 30 days</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Average BMI</div>
          <div className="kpi-value">{kpis.average_bmi ?? 0}</div>
          <div className="kpi-sub">kg/m² across cohort</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Diabetes Prevalence</div>
          <div className="kpi-value">{kpis.diabetes_prevalence_pct ?? 0}%</div>
          <div className="kpi-sub">Diagnosed cohort share</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">High-Risk Patients</div>
          <div className="kpi-value" style={{ color: "var(--danger)" }}>
            {kpis.high_risk_patients ?? 0}
          </div>
          <div className="kpi-sub">HIGH or CRITICAL segment</div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <div className="card-header">
            <h2 className="card-title">Patient Age Distribution</h2>
          </div>
          <div style={{ width: "100%", height: 260 }}>
            <ResponsiveContainer>
              <BarChart data={analytics?.age_distribution || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="bucket" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#0f62a5" name="Patients" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="card-title">Gender Distribution</h2>
          </div>
          <div style={{ width: "100%", height: 260 }}>
            <ResponsiveContainer>
              <PieChart>
                <Pie
                  data={analytics?.gender_distribution || []}
                  dataKey="count"
                  nameKey="label"
                  cx="50%"
                  cy="50%"
                  outerRadius={90}
                  label
                >
                  {(analytics?.gender_distribution || []).map((_: unknown, idx: number) => (
                    <Cell key={idx} fill={CHART_COLORS[idx % CHART_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="card-title">Top Medical Conditions</h2>
          </div>
          <div style={{ width: "100%", height: 260 }}>
            <ResponsiveContainer>
              <BarChart data={analytics?.disease_prevalence || []} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" allowDecimals={false} />
                <YAxis type="category" dataKey="condition" width={150} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#0e9f6e" name="Cases" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="card-title">Patient Visit Trends</h2>
          </div>
          <div style={{ width: "100%", height: 260 }}>
            <ResponsiveContainer>
              <LineChart data={analytics?.visit_trends || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Line type="monotone" dataKey="visits" stroke="#0f62a5" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
