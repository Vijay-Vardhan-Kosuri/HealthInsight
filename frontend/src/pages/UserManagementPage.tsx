import React, { useEffect, useState } from "react";
import { ErrorAlert, LoadingState, SuccessAlert } from "../components/CommonUI";
import { apiClient, extractApiError } from "../services/api";

export const UserManagementPage: React.FC = () => {
  const [users, setUsers] = useState<any[]>([]);
  const [roles, setRoles] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const [showCreate, setShowCreate] = useState(false);
  const [newUser, setNewUser] = useState({
    email: "",
    first_name: "",
    last_name: "",
    password: "",
    role_codes: ["doctor"],
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const [uRes, rRes] = await Promise.all([
        apiClient.get("/users/", { params: search ? { search } : {} }),
        apiClient.get("/roles/"),
      ]);
      setUsers(uRes.data.results || []);
      setRoles(rRes.data.results || rRes.data || []);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      await apiClient.post("/users/", newUser);
      setSuccess(`Created user ${newUser.email}.`);
      setShowCreate(false);
      setNewUser({ email: "", first_name: "", last_name: "", password: "", role_codes: ["doctor"] });
      loadData();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleToggleActive = async (u: any) => {
    try {
      const action = u.is_active ? "deactivate" : "activate";
      await apiClient.post(`/users/${u.id}/${action}/`);
      setSuccess(`User ${u.email} ${action}d.`);
      loadData();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleAssignRole = async (userId: string, roleCode: string) => {
    try {
      await apiClient.post(`/users/${userId}/assign-roles/`, { role_codes: [roleCode] });
      setSuccess("User role updated.");
      loadData();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading) return <LoadingState message="Loading user accounts..." />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">User Management</h1>
          <p className="page-description">Create staff accounts, assign roles, and manage access</p>
        </div>
        <button type="button" className="btn btn-primary" onClick={() => setShowCreate((p) => !p)}>
          {showCreate ? "Cancel" : "+ Create User"}
        </button>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      {showCreate && (
        <form onSubmit={handleCreateUser} className="card">
          <h2 className="card-title" style={{ marginBottom: "12px" }}>Create New User</h2>
          <div className="form-grid">
            <div className="form-group">
              <label className="form-label">First Name</label>
              <input
                className="form-control"
                value={newUser.first_name}
                onChange={(e) => setNewUser({ ...newUser, first_name: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label">Last Name</label>
              <input
                className="form-control"
                value={newUser.last_name}
                onChange={(e) => setNewUser({ ...newUser, last_name: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label">Email</label>
              <input
                type="email"
                className="form-control"
                value={newUser.email}
                onChange={(e) => setNewUser({ ...newUser, email: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label">Temporary Password</label>
              <input
                type="password"
                className="form-control"
                minLength={8}
                value={newUser.password}
                onChange={(e) => setNewUser({ ...newUser, password: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label">Role</label>
              <select
                className="form-control"
                value={newUser.role_codes[0]}
                onChange={(e) => setNewUser({ ...newUser, role_codes: [e.target.value] })}
              >
                {roles.map((r) => (
                  <option key={r.id} value={r.code}>{r.name}</option>
                ))}
              </select>
            </div>
          </div>
          <button type="submit" className="btn btn-primary">Save User</button>
        </form>
      )}

      <div className="card">
        <div style={{ display: "flex", gap: "8px", marginBottom: "14px" }}>
          <input
            className="form-control"
            style={{ maxWidth: "320px" }}
            placeholder="Search by name or email..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <button type="button" className="btn btn-secondary" onClick={loadData}>Search</button>
        </div>

        <div className="table-responsive">
          <table className="table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Role</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id}>
                  <td><strong>{u.full_name}</strong></td>
                  <td>{u.email}</td>
                  <td>
                    <select
                      className="form-control"
                      style={{ minWidth: "160px" }}
                      value={u.roles?.[0] || ""}
                      onChange={(e) => handleAssignRole(u.id, e.target.value)}
                    >
                      {roles.map((r) => (
                        <option key={r.id} value={r.code}>{r.name}</option>
                      ))}
                    </select>
                  </td>
                  <td>
                    <span className={`badge ${u.is_active ? "badge-success" : "badge-danger"}`}>
                      {u.is_active ? "Active" : "Inactive"}
                    </span>
                  </td>
                  <td>
                    <button
                      type="button"
                      className={`btn btn-sm ${u.is_active ? "btn-danger" : "btn-primary"}`}
                      onClick={() => handleToggleActive(u)}
                    >
                      {u.is_active ? "Deactivate User" : "Activate User"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
