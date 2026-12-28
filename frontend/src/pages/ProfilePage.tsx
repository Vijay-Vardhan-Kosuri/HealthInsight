import React, { useState } from "react";
import { ErrorAlert, SuccessAlert } from "../components/CommonUI";
import { useAuth } from "../context/AuthContext";
import { apiClient, extractApiError } from "../services/api";

export const ProfilePage: React.FC = () => {
  const { user, refreshProfile } = useAuth();
  const [form, setForm] = useState({
    first_name: user?.first_name || "",
    last_name: user?.last_name || "",
    phone: user?.phone || "",
    job_title: user?.job_title || "",
  });
  const [pwForm, setPwForm] = useState({
    current_password: "",
    new_password: "",
    confirm_password: "",
  });
  const [mfaSecret, setMfaSecret] = useState<string | null>(null);
  const [otpCode, setOtpCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const handleUpdateProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      await apiClient.patch("/auth/me/", form);
      await refreshProfile();
      setSuccess("Profile updated successfully.");
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      await apiClient.post("/auth/change-password/", pwForm);
      setSuccess("Password changed successfully.");
      setPwForm({ current_password: "", new_password: "", confirm_password: "" });
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleSetupMFA = async () => {
    try {
      const res = await apiClient.post("/auth/mfa/setup/");
      setMfaSecret(res.data.secret);
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleVerifyMFA = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiClient.post("/auth/mfa/verify/", { otp_code: otpCode });
      setMfaSecret(null);
      setOtpCode("");
      await refreshProfile();
      setSuccess("Multi-Factor Authentication enabled.");
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">User Profile & Security</h1>
          <p className="page-description">{user?.email} • Roles: {user?.roles.join(", ")}</p>
        </div>
      </div>

      <ErrorAlert message={error} onDismiss={() => setError(null)} />
      <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

      <div className="grid-2">
        <form onSubmit={handleUpdateProfile} className="card">
          <h2 className="card-title" style={{ marginBottom: "12px" }}>Personal Details</h2>
          <div className="form-group">
            <label className="form-label">First Name</label>
            <input
              className="form-control"
              value={form.first_name}
              onChange={(e) => setForm({ ...form, first_name: e.target.value })}
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label">Last Name</label>
            <input
              className="form-control"
              value={form.last_name}
              onChange={(e) => setForm({ ...form, last_name: e.target.value })}
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label">Phone</label>
            <input
              className="form-control"
              value={form.phone}
              onChange={(e) => setForm({ ...form, phone: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label className="form-label">Job Title</label>
            <input
              className="form-control"
              value={form.job_title}
              onChange={(e) => setForm({ ...form, job_title: e.target.value })}
            />
          </div>
          <button type="submit" className="btn btn-primary">Update Profile</button>
        </form>

        <form onSubmit={handleChangePassword} className="card">
          <h2 className="card-title" style={{ marginBottom: "12px" }}>Change Password</h2>
          <div className="form-group">
            <label className="form-label">Current Password</label>
            <input
              type="password"
              className="form-control"
              value={pwForm.current_password}
              onChange={(e) => setPwForm({ ...pwForm, current_password: e.target.value })}
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label">New Password</label>
            <input
              type="password"
              className="form-control"
              minLength={8}
              value={pwForm.new_password}
              onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })}
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label">Confirm New Password</label>
            <input
              type="password"
              className="form-control"
              minLength={8}
              value={pwForm.confirm_password}
              onChange={(e) => setPwForm({ ...pwForm, confirm_password: e.target.value })}
              required
            />
          </div>
          <button type="submit" className="btn btn-primary">Change Password</button>
        </form>
      </div>

      <div className="card">
        <h2 className="card-title" style={{ marginBottom: "8px" }}>Multi-Factor Authentication (TOTP)</h2>
        <p style={{ color: "var(--text-secondary)", marginBottom: "12px" }}>
          Status: <strong>{user?.mfa_enabled ? "Enabled" : "Not Enabled"}</strong>
        </p>
        {!user?.mfa_enabled && !mfaSecret && (
          <button type="button" className="btn btn-secondary" onClick={handleSetupMFA}>
            Enable MFA
          </button>
        )}
        {mfaSecret && (
          <form onSubmit={handleVerifyMFA} style={{ maxWidth: "340px" }}>
            <p style={{ fontSize: "0.85rem", marginBottom: "8px" }}>
              Authenticator Secret: <code>{mfaSecret}</code>
            </p>
            <div className="form-group">
              <label className="form-label">Enter 6-Digit Code</label>
              <input
                className="form-control"
                value={otpCode}
                onChange={(e) => setOtpCode(e.target.value)}
                required
              />
            </div>
            <button type="submit" className="btn btn-primary">Verify & Activate MFA</button>
          </form>
        )}
      </div>
    </div>
  );
};
