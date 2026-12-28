import React, { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ErrorAlert, LoadingState, SuccessAlert } from "../components/CommonUI";
import { useAuth } from "../context/AuthContext";
import { apiClient, extractApiError } from "../services/api";

export const ModelPerformancePage: React.FC = () => {
  const { hasRole } = useAuth();
  const canTrain = hasRole("super_admin", "data_analyst");

  const [versions, setVersions] = useState<any[]>([]);
  const [disease, setDisease] = useState("DIABETES");
  const [algorithm, setAlgorithm] = useState("gradient_boosting");
  const [loading, setLoading] = useState(true);
  const [training, setTraining] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadVersions = async () => {
    setLoading(true);
    try {
      const res = await apiClient.get("/models/versions/");
      setVersions(res.data || []);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadVersions();
  }, []);

  const handleTrain = async (e: React.FormEvent) => {
    e.preventDefault();
    setTraining(true);
    setError(null);
    setSuccess(null);
    try {
      await apiClient.post("/models/train/", {
        disease_type: disease,
        algorithm,
        set_production: true,
      });
      setSuccess(`Trained and promoted ${disease} (${algorithm}) model.`);
      loadVersions();
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setTraining(false);
    }
  };

  const handleActivate = async (versionId: string) => {
    try {
      await apiClient.post("/models/activate-version/", { version_id: versionId });
      setSuccess("Model version activated for production inference.");
      loadVersions();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading) return <LoadingState message="Loading ML model registry..." />;

  const chartData = versions.slice(0, 10).map((v) => ({
    name: `${v.disease_type.slice(0, 4)}-${v.algorithm.slice(0, 6)}`,
    ROC_AUC: v.metrics?.roc_auc ?? 0,
    F1: v.metrics?.f1_score ?? 0,
    Accuracy: v.metrics?.accuracy ?? 0,
  }));

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">ML Model Performance & Comparison</h1>
          <p className="page-description">Evaluate, compare, train, and promote clinically scoped classifiers</p>
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      {canTrain && (
        <form onSubmit={handleTrain} className="card">
          <h2 className="card-title" style={{ marginBottom: "12px" }}>Train New Model Version</h2>
          <div className="form-grid" style={{ alignItems: "end" }}>
            <div className="form-group" style={{ marginBottom: 0 }}>
              <label className="form-label">Disease Scope</label>
              <select className="form-control" value={disease} onChange={(e) => setDisease(e.target.value)}>
                <option value="DIABETES">Diabetes</option>
                <option value="CARDIOVASCULAR">Cardiovascular</option>
                <option value="HYPERTENSION">Hypertension</option>
                <option value="CKD">Chronic Kidney Disease</option>
              </select>
            </div>
            <div className="form-group" style={{ marginBottom: 0 }}>
              <label className="form-label">Algorithm</label>
              <select className="form-control" value={algorithm} onChange={(e) => setAlgorithm(e.target.value)}>
                <option value="logistic_regression">Logistic Regression</option>
                <option value="decision_tree">Decision Tree</option>
                <option value="random_forest">Random Forest</option>
                <option value="svm">Support Vector Machine (SVM)</option>
                <option value="gradient_boosting">Gradient Boosting</option>
              </select>
            </div>
            <button type="submit" className="btn btn-primary" disabled={training}>
              {training ? "Training..." : "Train & Evaluate Model"}
            </button>
          </div>
        </form>
      )}

      <div className="card">
        <h2 className="card-title" style={{ marginBottom: "12px" }}>Model Comparison Chart</h2>
        <div style={{ width: "100%", height: 280 }}>
          <ResponsiveContainer>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis domain={[0, 1]} />
              <Tooltip />
              <Legend />
              <Bar dataKey="ROC_AUC" fill="#0f62a5" />
              <Bar dataKey="Accuracy" fill="#0e9f6e" />
              <Bar dataKey="F1" fill="#d97706" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card">
        <h2 className="card-title" style={{ marginBottom: "12px" }}>Registered Model Versions ({versions.length})</h2>
        <div className="table-responsive">
          <table className="table">
            <thead>
              <tr>
                <th>Disease</th>
                <th>Algorithm</th>
                <th>Version</th>
                <th>Accuracy</th>
                <th>Precision / Recall</th>
                <th>ROC-AUC</th>
                <th>Status</th>
                {canTrain && <th>Action</th>}
              </tr>
            </thead>
            <tbody>
              {versions.map((v) => (
                <tr key={v.id}>
                  <td><strong>{v.disease_type}</strong></td>
                  <td>{v.algorithm}</td>
                  <td>{v.version}</td>
                  <td>{v.metrics?.accuracy ?? "—"}</td>
                  <td>{v.metrics?.precision ?? "—"} / {v.metrics?.recall ?? "—"}</td>
                  <td>{v.metrics?.roc_auc ?? "—"}</td>
                  <td>
                    <span className={`badge ${v.is_production ? "badge-success" : "badge-neutral"}`}>
                      {v.is_production ? "Production" : "Archived"}
                    </span>
                  </td>
                  {canTrain && (
                    <td>
                      {!v.is_production && (
                        <button
                          type="button"
                          className="btn btn-sm btn-secondary"
                          onClick={() => handleActivate(v.id)}
                        >
                          Activate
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
