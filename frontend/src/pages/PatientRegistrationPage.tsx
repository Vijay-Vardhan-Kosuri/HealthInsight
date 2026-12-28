import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { ErrorAlert } from "../components/CommonUI";
import { apiClient, extractApiError } from "../services/api";

export const PatientRegistrationPage: React.FC = () => {
  const navigate = useNavigate();
  const [orgs, setOrgs] = useState<Array<{ id: string; name: string }>>([]);
  const [depts, setDepts] = useState<Array<{ id: string; name: string }>>([]);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const [form, setForm] = useState({
    organization: "",
    department: "",
    first_name: "",
    last_name: "",
    date_of_birth: "",
    sex: "MALE",
    blood_group: "O+",
    height_cm: "170",
    weight_kg: "70",
    systolic_bp: "120",
    diastolic_bp: "80",
    heart_rate: "72",
    smoking_status: "NEVER",
    alcohol_use: "NONE",
    notes: "",
    contact_email: "",
    contact_phone: "",
    city: "",
    state: "",
  });

  useEffect(() => {
    const loadRefs = async () => {
      try {
        const [orgRes, deptRes] = await Promise.all([
          apiClient.get("/organizations/"),
          apiClient.get("/organizations/departments/"),
        ]);
        const orgList = orgRes.data.results || orgRes.data;
        const deptList = deptRes.data.results || deptRes.data;
        setOrgs(orgList);
        setDepts(deptList);
        if (orgList.length > 0) {
          setForm((prev) => ({ ...prev, organization: orgList[0].id }));
        }
      } catch {
        // ignore
      }
    };
    loadRefs();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const payload = {
        organization: form.organization,
        department: form.department || null,
        first_name: form.first_name.trim(),
        last_name: form.last_name.trim(),
        date_of_birth: form.date_of_birth,
        sex: form.sex,
        blood_group: form.blood_group,
        height_cm: form.height_cm ? Number(form.height_cm) : null,
        weight_kg: form.weight_kg ? Number(form.weight_kg) : null,
        systolic_bp: form.systolic_bp ? Number(form.systolic_bp) : null,
        diastolic_bp: form.diastolic_bp ? Number(form.diastolic_bp) : null,
        heart_rate: form.heart_rate ? Number(form.heart_rate) : null,
        smoking_status: form.smoking_status,
        alcohol_use: form.alcohol_use,
        notes: form.notes,
        contact: {
          email: form.contact_email,
          phone: form.contact_phone,
          city: form.city,
          state: form.state,
        },
      };
      const res = await apiClient.post("/patients/", payload);
      navigate(`/patients/${res.data.id}`);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Patient Registration</h1>
          <p className="page-description">Register a new patient and baseline clinical indicators</p>
        </div>
        <button type="button" className="btn btn-secondary" onClick={() => navigate("/patients")}>
          Cancel
        </button>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />

      <form onSubmit={handleSubmit} className="card">
        <h2 className="card-title" style={{ marginBottom: "14px" }}>Demographics & Assignment</h2>
        <div className="form-grid">
          <div className="form-group">
            <label className="form-label" htmlFor="p-first">First Name</label>
            <input
              id="p-first"
              className="form-control"
              value={form.first_name}
              onChange={(e) => setForm({ ...form, first_name: e.target.value })}
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-last">Last Name</label>
            <input
              id="p-last"
              className="form-control"
              value={form.last_name}
              onChange={(e) => setForm({ ...form, last_name: e.target.value })}
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-dob">Date of Birth</label>
            <input
              id="p-dob"
              type="date"
              className="form-control"
              value={form.date_of_birth}
              onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })}
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-sex">Sex</label>
            <select
              id="p-sex"
              className="form-control"
              value={form.sex}
              onChange={(e) => setForm({ ...form, sex: e.target.value })}
            >
              <option value="MALE">Male</option>
              <option value="FEMALE">Female</option>
              <option value="OTHER">Other</option>
            </select>
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-bg">Blood Group</label>
            <select
              id="p-bg"
              className="form-control"
              value={form.blood_group}
              onChange={(e) => setForm({ ...form, blood_group: e.target.value })}
            >
              {["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-", "UNKNOWN"].map((bg) => (
                <option key={bg} value={bg}>{bg}</option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-org">Organization</label>
            <select
              id="p-org"
              className="form-control"
              value={form.organization}
              onChange={(e) => setForm({ ...form, organization: e.target.value })}
              required
            >
              {orgs.map((o) => (
                <option key={o.id} value={o.id}>{o.name}</option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-dept">Department</label>
            <select
              id="p-dept"
              className="form-control"
              value={form.department}
              onChange={(e) => setForm({ ...form, department: e.target.value })}
            >
              <option value="">Select Department</option>
              {depts.map((d) => (
                <option key={d.id} value={d.id}>{d.name}</option>
              ))}
            </select>
          </div>
        </div>

        <h2 className="card-title" style={{ margin: "18px 0 14px" }}>Baseline Vitals & Contact</h2>
        <div className="form-grid">
          <div className="form-group">
            <label className="form-label" htmlFor="p-height">Height (cm)</label>
            <input
              id="p-height"
              type="number"
              step="0.1"
              className="form-control"
              value={form.height_cm}
              onChange={(e) => setForm({ ...form, height_cm: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-weight">Weight (kg)</label>
            <input
              id="p-weight"
              type="number"
              step="0.1"
              className="form-control"
              value={form.weight_kg}
              onChange={(e) => setForm({ ...form, weight_kg: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-sbp">Systolic BP (mmHg)</label>
            <input
              id="p-sbp"
              type="number"
              className="form-control"
              value={form.systolic_bp}
              onChange={(e) => setForm({ ...form, systolic_bp: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-dbp">Diastolic BP (mmHg)</label>
            <input
              id="p-dbp"
              type="number"
              className="form-control"
              value={form.diastolic_bp}
              onChange={(e) => setForm({ ...form, diastolic_bp: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-hr">Heart Rate (bpm)</label>
            <input
              id="p-hr"
              type="number"
              className="form-control"
              value={form.heart_rate}
              onChange={(e) => setForm({ ...form, heart_rate: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-phone">Phone</label>
            <input
              id="p-phone"
              className="form-control"
              value={form.contact_phone}
              onChange={(e) => setForm({ ...form, contact_phone: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-email">Contact Email</label>
            <input
              id="p-email"
              type="email"
              className="form-control"
              value={form.contact_email}
              onChange={(e) => setForm({ ...form, contact_email: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="p-city">City</label>
            <input
              id="p-city"
              className="form-control"
              value={form.city}
              onChange={(e) => setForm({ ...form, city: e.target.value })}
            />
          </div>
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="p-notes">Clinical Notes</label>
          <textarea
            id="p-notes"
            className="form-control"
            rows={3}
            value={form.notes}
            onChange={(e) => setForm({ ...form, notes: e.target.value })}
          />
        </div>

        <div style={{ display: "flex", gap: "10px", justifyContent: "flex-end" }}>
          <button type="button" className="btn btn-secondary" onClick={() => navigate("/patients")}>
            Cancel
          </button>
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? "Saving Patient..." : "Save Patient"}
          </button>
        </div>
      </form>
    </div>
  );
};
