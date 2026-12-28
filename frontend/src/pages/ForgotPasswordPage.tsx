import React, { useState } from "react";
import { Link } from "react-router-dom";
import { ErrorAlert, SuccessAlert } from "../components/CommonUI";
import { apiClient, extractApiError } from "../services/api";

export const ForgotPasswordPage: React.FC = () => {
  const [email, setEmail] = useState("");
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [step, setStep] = useState<"request" | "confirm">("request");
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleRequest = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    setSubmitting(true);
    try {
      const res = await apiClient.post("/auth/password-reset/", { email });
      setSuccess(res.data.message);
      if (res.data.debug_token) {
        setToken(res.data.debug_token);
      }
      setStep("confirm");
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleConfirm = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    setSubmitting(true);
    try {
      const res = await apiClient.post("/auth/password-reset/confirm/", {
        token,
        new_password: newPassword,
        confirm_password: confirmPassword,
      });
      setSuccess(res.data.message);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-card">
        <h1 style={{ fontSize: "1.45rem", marginBottom: "6px" }}>Reset Password</h1>
        <p style={{ color: "var(--text-secondary)", fontSize: "0.88rem", marginBottom: "18px" }}>
          Recover access to your HealthInsight account
        </p>

        <ErrorAlert message={error} onDismiss={() => setError(null)} />
        <SuccessAlert message={success} onDismiss={() => setSuccess(null)} />

        {step === "request" ? (
          <form onSubmit={handleRequest}>
            <div className="form-group">
              <label className="form-label" htmlFor="reset-email">Account Email</label>
              <input
                id="reset-email"
                type="email"
                className="form-control"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
            <button type="submit" className="btn btn-primary" style={{ width: "100%" }} disabled={submitting}>
              {submitting ? "Sending..." : "Send Reset Instructions"}
            </button>
          </form>
        ) : (
          <form onSubmit={handleConfirm}>
            <div className="form-group">
              <label className="form-label" htmlFor="reset-token">Reset Token</label>
              <input
                id="reset-token"
                className="form-control"
                value={token}
                onChange={(e) => setToken(e.target.value)}
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label" htmlFor="reset-new-pass">New Password</label>
              <input
                id="reset-new-pass"
                type="password"
                className="form-control"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label" htmlFor="reset-confirm-pass">Confirm New Password</label>
              <input
                id="reset-confirm-pass"
                type="password"
                className="form-control"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
              />
            </div>
            <button type="submit" className="btn btn-primary" style={{ width: "100%" }} disabled={submitting}>
              {submitting ? "Resetting..." : "Confirm Password Reset"}
            </button>
          </form>
        )}

        <div style={{ marginTop: "16px", textAlign: "center", fontSize: "0.85rem" }}>
          <Link to="/login">Back to Sign In</Link>
        </div>
      </div>
    </div>
  );
};
