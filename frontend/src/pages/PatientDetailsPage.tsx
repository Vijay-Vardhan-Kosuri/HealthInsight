import React, { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { ErrorAlert, LoadingState, SuccessAlert } from "../components/CommonUI";
import { useAuth } from "../context/AuthContext";
import { apiClient, extractApiError } from "../services/api";
import { Patient } from "../types";

export const PatientDetailsPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { hasRole } = useAuth();
  const canEdit = hasRole("super_admin", "hospital_admin", "doctor");

  const [patient, setPatient] = useState<Patient | null>(null);
  const [observations, setObservations] = useState<any[]>([]);
  const [conditions, setConditions] = useState<any[]>([]);
  const [allergies, setAllergies] = useState<any[]>([]);
  const [medications, setMedications] = useState<any[]>([]);
  const [editing, setEditing] = useState(false);
  const [editForm, setEditForm] = useState({
    height_cm: "",
    weight_kg: "",
    systolic_bp: "",
    diastolic_bp: "",
    heart_rate: "",
    status: "ACTIVE",
    notes: "",
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadPatient = async () => {
    if (!id) return;
    setLoading(true);
    setError(null);
    try {
      const [pRes, obsRes, condRes, allRes, medRes] = await Promise.all([
        apiClient.get<Patient>(`/patients/${id}/`),
        apiClient.get(`/clinical-observations/?patient=${id}`),
        apiClient.get(`/medical-history/conditions/?patient=${id}`),
        apiClient.get(`/medical-history/allergies/?patient=${id}`),
        apiClient.get(`/medical-history/medications/?patient=${id}`),
      ]);
      const p = pRes.data;
      setPatient(p);
      setEditForm({
        height_cm: p.height_cm ? String(p.height_cm) : "",
        weight_kg: p.weight_kg ? String(p.weight_kg) : "",
        systolic_bp: p.systolic_bp ? String(p.systolic_bp) : "",
        diastolic_bp: p.diastolic_bp ? String(p.diastolic_bp) : "",
        heart_rate: p.heart_rate ? String(p.heart_rate) : "",
        status: p.status,
        notes: p.notes || "",
      });
      setObservations(obsRes.data.results || []);
      setConditions(condRes.data.results || []);
      setAllergies(allRes.data.results || []);
      setMedications(medRes.data.results || []);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPatient();
  }, [id]);

  const handleSaveEdit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!patient) return;
    try {
      const res = await apiClient.patch<Patient>(`/patients/${patient.id}/`, {
        height_cm: editForm.height_cm ? Number(editForm.height_cm) : null,
        weight_kg: editForm.weight_kg ? Number(editForm.weight_kg) : null,
        systolic_bp: editForm.systolic_bp ? Number(editForm.systolic_bp) : null,
        diastolic_bp: editForm.diastolic_bp ? Number(editForm.diastolic_bp) : null,
        heart_rate: editForm.heart_rate ? Number(editForm.heart_rate) : null,
        status: editForm.status,
        notes: editForm.notes,
      });
      setPatient(res.data);
      setEditing(false);
      setSuccess("Patient record updated successfully.");
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleGenerateSummaryPdf = async () => {
    if (!patient) return;
    try {
      await apiClient.post("/reports/generate/", {
        report_type: "PATIENT_SUMMARY",
        export_format: "PDF",
        patient_id: patient.id,
      });
      setSuccess("Patient summary PDF report generated. View it in Reports.");
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading) return <LoadingState message="Loading patient profile..." />;
  if (!patient) return <ErrorAlert message={error || "Patient not found."} />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">{patient.full_name}</h1>
          <p className="page-description">
            {patient.patient_code} • {patient.age} yrs • {patient.sex} • Blood Group {patient.blood_group}
          </p>
        </div>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <button type="button" className="btn btn-secondary" onClick={() => navigate("/patients")}>
            Back to Directory
          </button>
          <button type="button" className="btn btn-secondary" onClick={handleGenerateSummaryPdf}>
            Generate PDF Summary
          </button>
          {canEdit && (
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => setEditing((prev) => !prev)}
            >
              {editing ? "Cancel Edit" : "Edit Patient"}
            </button>
          )}
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      {editing && (
        <form onSubmit={handleSaveEdit} className="card">
          <h2 className="card-title" style={{ marginBottom: "12px" }}>Edit Clinical Vitals & Status</h2>
          <div className="form-grid">
            <div className="form-group">
              <label className="form-label">Height (cm)</label>
              <input
                type="number"
                step="0.1"
                className="form-control"
                value={editForm.height_cm}
                onChange={(e) => setEditForm({ ...editForm, height_cm: e.target.value })}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Weight (kg)</label>
              <input
                type="number"
                step="0.1"
                className="form-control"
                value={editForm.weight_kg}
                onChange={(e) => setEditForm({ ...editForm, weight_kg: e.target.value })}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Systolic BP</label>
              <input
                type="number"
                className="form-control"
                value={editForm.systolic_bp}
                onChange={(e) => setEditForm({ ...editForm, systolic_bp: e.target.value })}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Diastolic BP</label>
              <input
                type="number"
                className="form-control"
                value={editForm.diastolic_bp}
                onChange={(e) => setEditForm({ ...editForm, diastolic_bp: e.target.value })}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Heart Rate</label>
              <input
                type="number"
                className="form-control"
                value={editForm.heart_rate}
                onChange={(e) => setEditForm({ ...editForm, heart_rate: e.target.value })}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Status</label>
              <select
                className="form-control"
                value={editForm.status}
                onChange={(e) => setEditForm({ ...editForm, status: e.target.value })}
              >
                <option value="ACTIVE">Active</option>
                <option value="CRITICAL">Critical</option>
                <option value="DISCHARGED">Discharged</option>
                <option value="INACTIVE">Inactive</option>
              </select>
            </div>
          </div>
          <div style={{ display: "flex", justifyContent: "flex-end", gap: "8px" }}>
            <button type="button" className="btn btn-secondary" onClick={() => setEditing(false)}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary">Save</button>
          </div>
        </form>
      )}

      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label">BMI</div>
          <div className="kpi-value">{patient.bmi ?? "N/A"}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Blood Pressure</div>
          <div className="kpi-value">{patient.blood_pressure || "N/A"}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Heart Rate</div>
          <div className="kpi-value">{patient.heart_rate ?? "N/A"} bpm</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Status</div>
          <div className="kpi-value" style={{ fontSize: "1.2rem" }}>{patient.status}</div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h2 className="card-title" style={{ marginBottom: "10px" }}>Existing Conditions ({conditions.length})</h2>
          {conditions.length === 0 ? (
            <p style={{ color: "var(--text-secondary)" }}>No conditions recorded.</p>
          ) : (
            <ul style={{ paddingLeft: "18px" }}>
              {conditions.map((c) => (
                <li key={c.id} style={{ marginBottom: "6px" }}>
                  <strong>{c.condition_name}</strong> ({c.icd10_code}) — {c.severity} / {c.status}
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="card">
          <h2 className="card-title" style={{ marginBottom: "10px" }}>Allergies ({allergies.length}) & Medications ({medications.length})</h2>
          <p style={{ fontWeight: 600, fontSize: "0.85rem", marginBottom: "4px" }}>Allergies:</p>
          {allergies.length === 0 ? (
            <p style={{ color: "var(--text-secondary)", marginBottom: "10px" }}>None recorded.</p>
          ) : (
            <ul style={{ paddingLeft: "18px", marginBottom: "10px" }}>
              {allergies.map((a) => (
                <li key={a.id}>{a.allergen} ({a.severity}) — {a.reaction}</li>
              ))}
            </ul>
          )}
          <p style={{ fontWeight: 600, fontSize: "0.85rem", marginBottom: "4px" }}>Medications:</p>
          {medications.length === 0 ? (
            <p style={{ color: "var(--text-secondary)" }}>None recorded.</p>
          ) : (
            <ul style={{ paddingLeft: "18px" }}>
              {medications.map((m) => (
                <li key={m.id}>{m.medication_name} — {m.dosage}, {m.frequency}</li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <div className="card">
        <h2 className="card-title" style={{ marginBottom: "10px" }}>Recent Clinical Observations</h2>
        {observations.length === 0 ? (
          <p style={{ color: "var(--text-secondary)" }}>No observations recorded.</p>
        ) : (
          <div className="table-responsive">
            <table className="table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>BP</th>
                  <th>HR</th>
                  <th>Glucose</th>
                  <th>Cholesterol</th>
                  <th>HbA1c</th>
                </tr>
              </thead>
              <tbody>
                {observations.map((o) => (
                  <tr key={o.id}>
                    <td>{new Date(o.observed_at).toLocaleDateString()}</td>
                    <td>{o.systolic_bp && o.diastolic_bp ? `${o.systolic_bp}/${o.diastolic_bp}` : "—"}</td>
                    <td>{o.heart_rate ?? "—"}</td>
                    <td>{o.glucose_mg_dl ?? "—"}</td>
                    <td>{o.cholesterol_mg_dl ?? "—"}</td>
                    <td>{o.hba1c_percent ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
