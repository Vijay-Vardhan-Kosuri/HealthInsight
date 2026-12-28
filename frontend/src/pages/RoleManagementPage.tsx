import React, { useEffect, useState } from "react";
import { ErrorAlert, LoadingState, SuccessAlert } from "../components/CommonUI";
import { useAuth } from "../context/AuthContext";
import { apiClient, extractApiError } from "../services/api";

export const RoleManagementPage: React.FC = () => {
  const { hasRole } = useAuth();
  const isSuperAdmin = hasRole("super_admin");

  const [roles, setRoles] = useState<any[]>([]);
  const [permissions, setPermissions] = useState<any[]>([]);
  const [selectedRole, setSelectedRole] = useState<any>(null);
  const [selectedCodes, setSelectedCodes] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const [rRes, pRes] = await Promise.all([
        apiClient.get("/roles/"),
        apiClient.get("/permissions/?page_size=100"),
      ]);
      const rList = rRes.data.results || rRes.data || [];
      setRoles(rList);
      setPermissions(pRes.data.results || pRes.data || []);
      if (rList.length > 0 && !selectedRole) {
        setSelectedRole(rList[0]);
        setSelectedCodes((rList[0].permissions || []).map((p: any) => p.code));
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

  const handleSelectRole = (role: any) => {
    setSelectedRole(role);
    setSelectedCodes((role.permissions || []).map((p: any) => p.code));
  };

  const togglePerm = (code: string) => {
    setSelectedCodes((prev) =>
      prev.includes(code) ? prev.filter((c) => c !== code) : [...prev, code]
    );
  };

  const handleSavePermissions = async () => {
    if (!selectedRole) return;
    setError(null);
    setSuccess(null);
    try {
      await apiClient.put(`/roles/${selectedRole.id}/permissions/`, {
        permission_codes: selectedCodes,
      });
      setSuccess(`Updated permissions for role ${selectedRole.name}.`);
      loadData();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  if (loading) return <LoadingState message="Loading RBAC roles and permissions..." />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Role & Permission Management (RBAC)</h1>
          <p className="page-description">Inspect and configure granular module permissions per role</p>
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      <div className="grid-2">
        <div className="card">
          <h2 className="card-title" style={{ marginBottom: "12px" }}>Application Roles</h2>
          {roles.map((r) => (
            <div
              key={r.id}
              onClick={() => handleSelectRole(r)}
              style={{
                padding: "10px 12px",
                borderRadius: "6px",
                cursor: "pointer",
                marginBottom: "6px",
                border: "1px solid var(--border-color)",
                backgroundColor: selectedRole?.id === r.id ? "var(--primary-light)" : "#ffffff",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between" }}>
                <strong>{r.name}</strong>
                <span className="badge badge-info">{r.user_count} users</span>
              </div>
              <p style={{ fontSize: "0.8rem", color: "var(--text-secondary)", marginTop: "4px" }}>
                {r.description}
              </p>
            </div>
          ))}
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="card-title">
              Permissions: {selectedRole?.name || "Select Role"}
            </h2>
            {isSuperAdmin && selectedRole && (
              <button type="button" className="btn btn-primary btn-sm" onClick={handleSavePermissions}>
                Save Permissions
              </button>
            )}
          </div>
          <div style={{ maxHeight: "420px", overflowY: "auto" }}>
            {permissions.map((p) => (
              <label
                key={p.id}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "10px",
                  padding: "6px 0",
                  borderBottom: "1px solid #f1f5f9",
                  cursor: isSuperAdmin ? "pointer" : "default",
                }}
              >
                <input
                  type="checkbox"
                  checked={selectedCodes.includes(p.code)}
                  disabled={!isSuperAdmin}
                  onChange={() => togglePerm(p.code)}
                />
                <div>
                  <strong style={{ fontSize: "0.85rem" }}>{p.code}</strong>
                  <div style={{ fontSize: "0.78rem", color: "var(--text-secondary)" }}>
                    {p.name} ({p.module})
                  </div>
                </div>
              </label>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
