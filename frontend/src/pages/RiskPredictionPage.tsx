import React, { useEffect, useState } from "react";
import { ErrorAlert, LoadingState, RiskBadge, SuccessAlert } from "../components/CommonUI";
import { useAuth } from "../context/AuthContext";
import { apiClient, extractApiError } from "../services/api";
import { PredictionRecord } from "../types";

const DEFAULT_FEATURES: Record<string, Record<string, string>> = {
  DIABETES: {
    age: "52",
    bmi: "29.4",
    glucose_mg_dl: "148",
    hba1c_percent: "6.9",
    systolic_bp: "136",
    diastolic_bp: "86",
    physical_activity_score: "4",
    sex: "MALE",
    family_history: "YES",
  },
  CARDIOVASCULAR: {
    age: "58",
    bmi: "28.2",
    systolic_bp: "144",
    diastolic_bp: "90",
    cholesterol_mg_dl: "238",
    heart_rate: "82",
    glucose_mg_dl: "118",
    sex: "MALE",
    smoking: "YES",
  },
  HYPERTENSION: {
    age: "49",
    bmi: "27.5",
    systolic_bp: "138",
    diastolic_bp: "88",
    heart_rate: "78",
    sodium_intake_score: "7",
    sex: "FEMALE",
    smoking: "NO",
    alcohol_use: "MODERATE",
  },
  CKD: {
    age: "61",
    bmi: "26.8",
    systolic_bp: "142",
    creatinine_mg_dl: "1.6",
    glucose_mg_dl: "132",
    hemoglobin_g_dl: "11.4",
    sex: "MALE",
    diabetes_history: "YES",
    hypertension_history: "YES",
  },
};

export const RiskPredictionPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canRun = hasRole("super_admin", "hospital_admin", "doctor", "data_analyst");
  const canReview = hasRole("super_admin", "doctor");

  const [disease, setDisease] = useState("DIABETES");
  const [patientId, setPatientId] = useState("");
  const [patients, setPatients] = useState<any[]>([]);
  const [features, setFeatures] = useState<Record<string, string>>(DEFAULT_FEATURES.DIABETES);
  const [history, setHistory] = useState<PredictionRecord[]>([]);
  const [latestResult, setLatestResult] = useState<PredictionRecord | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const predRes = await apiClient.get("/predictions/");
      setHistory(predRes.data.results || []);
      if (hasRole("super_admin", "hospital_admin", "doctor")) {
        const pRes = await apiClient.get("/patients/?page_size=50");
        setPatients(pRes.data.results || []);
      }
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleDiseaseChange = (nextDisease: string) => {
    setDisease(nextDisease);
    setFeatures(DEFAULT_FEATURES[nextDisease]);
  };

  const handlePredict = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    setSubmitting(true);
    try {
      const parsedFeatures: Record<string, string | number> = {};
      for (const [k, v] of Object.entries(features)) {
        const num = Number(v);
        parsedFeatures[k] = Number.isNaN(num) || v === "" || ["sex", "family_history", "smoking", "alcohol_use", "diabetes_history", "hypertension_history"].includes(k)
          ? v
          : num;
      }
      const res = await apiClient.post<PredictionRecord>("/predictions/run/", {
        disease_type: disease,
        patient_id: patientId || null,
        features: parsedFeatures,
      });
      setLatestResult(res.data);
      setSuccess("Risk screening estimate generated.");
      loadData();
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleApproveForPatient = async (predId: string) => {
    try {
      await apiClient.post(`/predictions/${predId}/review/`, {
        approved_for_patient: true,
        review_notes: "Clinician reviewed and approved for patient visibility.",
      });
      setSuccess("Prediction reviewed and approved for patient portal.");
      loadData();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading) return <LoadingState message="Loading risk prediction workspace..." />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">ML Risk Prediction</h1>
          <p className="page-description">
            Clinically scoped risk screening models (analytical decision support only)
          </p>
        </div>
      </div>

      <div className="alert alert-warning">
        <strong>Clinical Safety Notice:</strong> ML predictions are screening and analytical support
        tools only. Never interpret outputs as confirmed diagnoses or treatment prescriptions.
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      {canRun && (
        <form onSubmit={handlePredict} className="card">
          <div className="card-header">
            <h2 className="card-title">Run Risk Screening</h2>
          </div>

          <div className="form-grid">
            <div className="form-group">
              <label className="form-label" htmlFor="pred-disease">Condition Model</label>
              <select
                id="pred-disease"
                className="form-control"
                value={disease}
                onChange={(e) => handleDiseaseChange(e.target.value)}
              >
                <option value="DIABETES">Diabetes Risk Model</option>
                <option value="CARDIOVASCULAR">Cardiovascular Risk Model</option>
                <option value="HYPERTENSION">Hypertension Risk Model</option>
                <option value="CKD">Chronic Kidney Disease (CKD) Model</option>
              </select>
            </div>
            {patients.length > 0 && (
              <div className="form-group">
                <label className="form-label" htmlFor="pred-patient">Link Patient (Optional)</label>
                <select
                  id="pred-patient"
                  className="form-control"
                  value={patientId}
                  onChange={(e) => setPatientId(e.target.value)}
                >
                  <option value="">De-identified Screening</option>
                  {patients.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.patient_code} — {p.full_name}
                    </option>
                  ))}
                </select>
              </div>
            )}
          </div>

          <div className="form-grid">
            {Object.entries(features).map(([key, val]) => (
              <div key={key} className="form-group">
                <label className="form-label" htmlFor={`feat-${key}`}>
                  {key.replace(/_/g, " ").toUpperCase()}
                </label>
                <input
                  id={`feat-${key}`}
                  className="form-control"
                  value={val}
                  onChange={(e) => setFeatures({ ...features, [key]: e.target.value })}
                  required
                />
              </div>
            ))}
          </div>

          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? "Running Model..." : "Generate Prediction"}
          </button>
        </form>
      )}

      {latestResult && (
        <div className="card" style={{ borderLeft: "4px solid var(--primary)" }}>
          <h2 className="card-title" style={{ marginBottom: "10px" }}>
            Latest Screening Output — {latestResult.disease_type}
          </h2>
          <div style={{ display: "flex", gap: "24px", flexWrap: "wrap", marginBottom: "12px" }}>
            <div>
              <span className="kpi-label">Risk Category</span>
              <div style={{ marginTop: "4px" }}><RiskBadge level={latestResult.risk_category} /></div>
            </div>
            <div>
              <span className="kpi-label">Estimated Probability</span>
              <div style={{ fontSize: "1.25rem", fontWeight: 700 }}>
                {(latestResult.probability * 100).toFixed(1)}%
              </div>
            </div>
            <div>
              <span className="kpi-label">Model & Version</span>
              <div>{latestResult.algorithm} ({latestResult.model_version_tag})</div>
            </div>
          </div>
          {latestResult.contributing_features.length > 0 && (
            <div style={{ marginBottom: "10px" }}>
              <strong style={{ fontSize: "0.85rem" }}>Top Contributing Features:</strong>{" "}
              {latestResult.contributing_features.map((f) => `${f.feature} (${f.importance})`).join(", ")}
            </div>
          )}
          <p style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>{latestResult.disclaimer}</p>
        </div>
      )}

      <div className="card">
        <h2 className="card-title" style={{ marginBottom: "12px" }}>Prediction History ({history.length})</h2>
        <div className="table-responsive">
          <table className="table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Patient</th>
                <th>Disease</th>
                <th>Risk</th>
                <th>Probability</th>
                <th>Model Version</th>
                <th>Reviewed</th>
                {canReview && <th>Actions</th>}
              </tr>
            </thead>
            <tbody>
              {history.map((item) => (
                <tr key={item.id}>
                  <td>{new Date(item.predicted_at).toLocaleDateString()}</td>
                  <td>{item.patient_name || "De-identified"}</td>
                  <td>{item.disease_type}</td>
                  <td><RiskBadge level={item.risk_category} /></td>
                  <td>{(item.probability * 100).toFixed(1)}%</td>
                  <td>{item.algorithm} ({item.model_version_tag})</td>
                  <td>{item.clinician_reviewed ? (item.approved_for_patient ? "Approved" : "Reviewed") : "Pending"}</td>
                  {canReview && (
                    <td>
                      {!item.approved_for_patient && (
                        <button
                          type="button"
                          className="btn btn-sm btn-secondary"
                          onClick={() => handleApproveForPatient(item.id)}
                        >
                          Review & Approve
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
