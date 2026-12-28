import React, { useEffect, useState } from "react";
import { ErrorAlert, LoadingState, SuccessAlert } from "../components/CommonUI";
import { useAuth } from "../context/AuthContext";
import { apiClient, extractApiError } from "../services/api";

export const MedicalHistoryPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canManage = hasRole("super_admin", "hospital_admin", "doctor");

  const [patients, setPatients] = useState<any[]>([]);
  const [conditionsCatalog, setConditionsCatalog] = useState<any[]>([]);
  const [selectedPatient, setSelectedPatient] = useState("");
  const [conditions, setConditions] = useState<any[]>([]);
  const [observations, setObservations] = useState<any[]>([]);
  const [labs, setLabs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const [newObs, setNewObs] = useState({
    systolic_bp: "125",
    diastolic_bp: "82",
    heart_rate: "76",
    glucose_mg_dl: "110",
    cholesterol_mg_dl: "190",
    hba1c_percent: "5.8",
    notes: "",
  });

  const [newCondId, setNewCondId] = useState("");

  const loadInitial = async () => {
    setLoading(true);
    try {
      const [pRes, catRes] = await Promise.all([
        apiClient.get("/patients/?page_size=50"),
        apiClient.get("/medical-history/conditions-catalog/"),
      ]);
      const pList = pRes.data.results || [];
      setPatients(pList);
      setConditionsCatalog(catRes.data.results || catRes.data || []);
      if (pList.length > 0 && !selectedPatient) {
        setSelectedPatient(pList[0].id);
      }
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const loadPatientHistory = async (pid: string) => {
    if (!pid) return;
    try {
      const [cRes, oRes, lRes] = await Promise.all([
        apiClient.get(`/medical-history/conditions/?patient=${pid}`),
        apiClient.get(`/clinical-observations/?patient=${pid}`),
        apiClient.get(`/medical-history/labs/?patient=${pid}`),
      ]);
      setConditions(cRes.data.results || []);
      setObservations(oRes.data.results || []);
      setLabs(lRes.data.results || []);
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  useEffect(() => {
    loadInitial();
  }, []);

  useEffect(() => {
    if (selectedPatient) loadPatientHistory(selectedPatient);
  }, [selectedPatient]);

  const handleAddObservation = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedPatient) return;
    setError(null);
    setSuccess(null);
    try {
      await apiClient.post("/clinical-observations/", {
        patient: selectedPatient,
        systolic_bp: Number(newObs.systolic_bp),
        diastolic_bp: Number(newObs.diastolic_bp),
        heart_rate: Number(newObs.heart_rate),
        glucose_mg_dl: Number(newObs.glucose_mg_dl),
        cholesterol_mg_dl: Number(newObs.cholesterol_mg_dl),
        hba1c_percent: Number(newObs.hba1c_percent),
        notes: newObs.notes,
      });
      setSuccess("Clinical observation recorded.");
      loadPatientHistory(selectedPatient);
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleAddCondition = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedPatient || !newCondId) return;
    try {
      await apiClient.post("/medical-history/conditions/", {
        patient: selectedPatient,
        condition: newCondId,
        severity: "MODERATE",
      });
      setSuccess("Medical condition added to patient record.");
      loadPatientHistory(selectedPatient);
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading) return <LoadingState message="Loading medical history..." />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Medical History & Clinical Observations</h1>
          <p className="page-description">Review diagnoses, vitals, and laboratory results</p>
        </div>
        <div style={{ minWidth: "260px" }}>
          <select
            className="form-control"
            value={selectedPatient}
            onChange={(e) => setSelectedPatient(e.target.value)}
            aria-label="Select Patient"
          >
            {patients.map((p) => (
              <option key={p.id} value={p.id}>
                {p.patient_code} — {p.full_name}
              </option>
            ))}
          </select>
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      {canManage && selectedPatient && (
        <div className="grid-2">
          <form onSubmit={handleAddObservation} className="card">
            <h2 className="card-title" style={{ marginBottom: "12px" }}>Record Clinical Observation</h2>
            <div className="form-grid">
              <div className="form-group">
                <label className="form-label">Systolic BP</label>
                <input
                  type="number"
                  className="form-control"
                  value={newObs.systolic_bp}
                  onChange={(e) => setNewObs({ ...newObs, systolic_bp: e.target.value })}
                />
              </div>
              <div className="form-group">
                <label className="form-label">Diastolic BP</label>
                <input
                  type="number"
                  className="form-control"
                  value={newObs.diastolic_bp}
                  onChange={(e) => setNewObs({ ...newObs, diastolic_bp: e.target.value })}
                />
              </div>
              <div className="form-group">
                <label className="form-label">Glucose (mg/dL)</label>
                <input
                  type="number"
                  step="0.1"
                  className="form-control"
                  value={newObs.glucose_mg_dl}
                  onChange={(e) => setNewObs({ ...newObs, glucose_mg_dl: e.target.value })}
                />
              </div>
              <div className="form-group">
                <label className="form-label">HbA1c (%)</label>
                <input
                  type="number"
                  step="0.1"
                  className="form-control"
                  value={newObs.hba1c_percent}
                  onChange={(e) => setNewObs({ ...newObs, hba1c_percent: e.target.value })}
                />
              </div>
            </div>
            <button type="submit" className="btn btn-primary">Save Observation</button>
          </form>

          <form onSubmit={handleAddCondition} className="card">
            <h2 className="card-title" style={{ marginBottom: "12px" }}>Add Medical Condition</h2>
            <div className="form-group">
              <label className="form-label">Condition (ICD-10)</label>
              <select
                className="form-control"
                value={newCondId}
                onChange={(e) => setNewCondId(e.target.value)}
                required
              >
                <option value="">Select Condition</option>
                {conditionsCatalog.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.icd10_code} — {c.name}
                  </option>
                ))}
              </select>
            </div>
            <button type="submit" className="btn btn-primary">Add Condition</button>
          </form>
        </div>
      )}

      <div className="card">
        <h2 className="card-title" style={{ marginBottom: "10px" }}>Diagnosed Conditions ({conditions.length})</h2>
        <div className="table-responsive">
          <table className="table">
            <thead>
              <tr>
                <th>ICD-10</th>
                <th>Condition</th>
                <th>Severity</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {conditions.map((c) => (
                <tr key={c.id}>
                  <td>{c.icd10_code}</td>
                  <td>{c.condition_name}</td>
                  <td>{c.severity}</td>
                  <td>{c.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <h2 className="card-title" style={{ marginBottom: "10px" }}>Laboratory Results ({labs.length})</h2>
        <div className="table-responsive">
          <table className="table">
            <thead>
              <tr>
                <th>Test</th>
                <th>Value</th>
                <th>Reference</th>
                <th>Flag</th>
                <th>Collected</th>
              </tr>
            </thead>
            <tbody>
              {labs.map((l) => (
                <tr key={l.id}>
                  <td>{l.test_name}</td>
                  <td>{l.value_numeric ?? l.value_text} {l.unit}</td>
                  <td>{l.reference_range}</td>
                  <td>
                    <span className={`badge ${l.is_abnormal ? "badge-danger" : "badge-success"}`}>
                      {l.is_abnormal ? "Abnormal" : "Normal"}
                    </span>
                  </td>
                  <td>{new Date(l.collected_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
