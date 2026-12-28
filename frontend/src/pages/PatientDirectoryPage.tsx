import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ConfirmModal,
  EmptyState,
  ErrorAlert,
  LoadingState,
  PaginationBar,
  SuccessAlert,
} from "../components/CommonUI";
import { useAuth } from "../context/AuthContext";
import { apiClient, extractApiError } from "../services/api";
import { PaginatedResponse, Patient } from "../types";

export const PatientDirectoryPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canCreate = hasRole("super_admin", "hospital_admin", "doctor");
  const canArchive = hasRole("super_admin", "hospital_admin");

  const [patients, setPatients] = useState<Patient[]>([]);
  const [totalCount, setTotalCount] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [sexFilter, setSexFilter] = useState("");
  const [archivedFilter, setArchivedFilter] = useState("false");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [archiveTarget, setArchiveTarget] = useState<Patient | null>(null);

  const fetchPatients = async (targetPage = page) => {
    setLoading(true);
    setError(null);
    try {
      const params: Record<string, string | number> = {
        page: targetPage,
        is_archived: archivedFilter,
      };
      if (search.trim()) params.search = search.trim();
      if (statusFilter) params.status = statusFilter;
      if (sexFilter) params.sex = sexFilter;
      const res = await apiClient.get<PaginatedResponse<Patient>>("/patients/", { params });
      setPatients(res.data.results);
      setTotalCount(res.data.count);
      setTotalPages(res.data.total_pages);
      setPage(res.data.current_page);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPatients(1);
  }, [statusFilter, sexFilter, archivedFilter]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    fetchPatients(1);
  };

  const handleResetFilters = () => {
    setSearch("");
    setStatusFilter("");
    setSexFilter("");
    setArchivedFilter("false");
    setTimeout(() => fetchPatients(1), 0);
  };

  const handleArchiveConfirm = async () => {
    if (!archiveTarget) return;
    try {
      const action = archiveTarget.is_archived ? "restore" : "archive";
      await apiClient.post(`/patients/${archiveTarget.id}/${action}/`);
      setSuccess(`Patient ${archiveTarget.patient_code} ${action}d successfully.`);
      setArchiveTarget(null);
      fetchPatients(page);
    } catch (err) {
      setError(extractApiError(err));
      setArchiveTarget(null);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Patient Directory</h1>
          <p className="page-description">Search, filter, and manage authorized patient records</p>
        </div>
        {canCreate && (
          <Link to="/patients/new" className="btn btn-primary">
            + Add Patient
          </Link>
        )}
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      <div className="card">
        <form onSubmit={handleSearch} className="form-grid" style={{ alignItems: "end" }}>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label" htmlFor="patient-search">Search</label>
            <input
              id="patient-search"
              className="form-control"
              placeholder="Name, Patient ID, Phone..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label" htmlFor="patient-status">Status</label>
            <select
              id="patient-status"
              className="form-control"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              <option value="">All Statuses</option>
              <option value="ACTIVE">Active</option>
              <option value="CRITICAL">Critical</option>
              <option value="DISCHARGED">Discharged</option>
              <option value="INACTIVE">Inactive</option>
            </select>
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label" htmlFor="patient-sex">Sex</label>
            <select
              id="patient-sex"
              className="form-control"
              value={sexFilter}
              onChange={(e) => setSexFilter(e.target.value)}
            >
              <option value="">All</option>
              <option value="MALE">Male</option>
              <option value="FEMALE">Female</option>
              <option value="OTHER">Other</option>
            </select>
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label" htmlFor="patient-archived">Record State</label>
            <select
              id="patient-archived"
              className="form-control"
              value={archivedFilter}
              onChange={(e) => setArchivedFilter(e.target.value)}
            >
              <option value="false">Active Records</option>
              <option value="true">Archived Records</option>
            </select>
          </div>
          <div style={{ display: "flex", gap: "8px" }}>
            <button type="submit" className="btn btn-primary">Search</button>
            <button type="button" className="btn btn-secondary" onClick={handleResetFilters}>
              Reset Filters
            </button>
          </div>
        </form>
      </div>

      {loading ? (
        <LoadingState message="Loading patient directory..." />
      ) : patients.length === 0 ? (
        <EmptyState
          title="No Patients Found"
          description="Try adjusting your search or filter criteria."
          action={
            <button type="button" className="btn btn-secondary" onClick={handleResetFilters}>
              Reset Filters
            </button>
          }
        />
      ) : (
        <div className="card">
          <div className="table-responsive">
            <table className="table">
              <thead>
                <tr>
                  <th>Patient ID</th>
                  <th>Name</th>
                  <th>Age / Sex</th>
                  <th>Blood Group</th>
                  <th>BMI</th>
                  <th>BP</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {patients.map((p) => (
                  <tr key={p.id}>
                    <td><strong>{p.patient_code}</strong></td>
                    <td>{p.full_name}</td>
                    <td>{p.age} yrs / {p.sex}</td>
                    <td>{p.blood_group}</td>
                    <td>{p.bmi ?? "—"}</td>
                    <td>{p.blood_pressure || "—"}</td>
                    <td>
                      <span className={`badge ${p.status === "CRITICAL" ? "badge-danger" : "badge-success"}`}>
                        {p.status}
                      </span>
                    </td>
                    <td style={{ display: "flex", gap: "6px" }}>
                      <Link to={`/patients/${p.id}`} className="btn btn-sm btn-primary">
                        View Details
                      </Link>
                      {canArchive && (
                        <button
                          type="button"
                          className="btn btn-sm btn-secondary"
                          onClick={() => setArchiveTarget(p)}
                        >
                          {p.is_archived ? "Restore" : "Archive"}
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <PaginationBar
            currentPage={page}
            totalPages={totalPages}
            totalCount={totalCount}
            onPageChange={(nextPage) => fetchPatients(nextPage)}
          />
        </div>
      )}

      <ConfirmModal
        open={Boolean(archiveTarget)}
        title={archiveTarget?.is_archived ? "Restore Patient Record" : "Archive Patient Record"}
        message={`Are you sure you want to ${archiveTarget?.is_archived ? "restore" : "archive"} ${archiveTarget?.full_name} (${archiveTarget?.patient_code})?`}
        confirmLabel={archiveTarget?.is_archived ? "Restore" : "Archive"}
        onConfirm={handleArchiveConfirm}
        onCancel={() => setArchiveTarget(null)}
      />
    </div>
  );
};
