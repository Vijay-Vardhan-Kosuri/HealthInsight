import React from "react";

export const LoadingState: React.FC<{ message?: string }> = ({ message = "Loading data..." }) => (
  <div className="card" style={{ textAlign: "center", padding: "36px 20px" }} role="status">
    <p style={{ color: "var(--text-secondary)", fontWeight: 500 }}>{message}</p>
  </div>
);

export const EmptyState: React.FC<{
  title: string;
  description: string;
  action?: React.ReactNode;
}> = ({ title, description, action }) => (
  <div className="card" style={{ textAlign: "center", padding: "36px 20px" }}>
    <h3 style={{ fontSize: "1.05rem", marginBottom: "6px" }}>{title}</h3>
    <p style={{ color: "var(--text-secondary)", fontSize: "0.875rem", marginBottom: "14px" }}>
      {description}
    </p>
    {action}
  </div>
);

export const ErrorAlert: React.FC<{ message: string | null; onDismiss?: () => void }> = ({
  message,
  onDismiss,
}) => {
  if (!message) return null;
  return (
    <div className="alert alert-error" role="alert" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
      <span>{message}</span>
      {onDismiss && (
        <button type="button" className="btn btn-sm btn-secondary" onClick={onDismiss}>
          Dismiss
        </button>
      )}
    </div>
  );
};

export const SuccessAlert: React.FC<{ message: string | null; onDismiss?: () => void }> = ({
  message,
  onDismiss,
}) => {
  if (!message) return null;
  return (
    <div className="alert alert-success" role="status" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
      <span>{message}</span>
      {onDismiss && (
        <button type="button" className="btn btn-sm btn-secondary" onClick={onDismiss}>
          Close
        </button>
      )}
    </div>
  );
};

export const ConfirmModal: React.FC<{
  open: boolean;
  title: string;
  message: string;
  confirmLabel?: string;
  onConfirm: () => void;
  onCancel: () => void;
  loading?: boolean;
}> = ({ open, title, message, confirmLabel = "Confirm", onConfirm, onCancel, loading }) => {
  if (!open) return null;
  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true">
      <div className="modal-content">
        <h3 style={{ marginBottom: "10px" }}>{title}</h3>
        <p style={{ color: "var(--text-secondary)", marginBottom: "18px" }}>{message}</p>
        <div style={{ display: "flex", justifyContent: "flex-end", gap: "10px" }}>
          <button type="button" className="btn btn-secondary" onClick={onCancel} disabled={loading}>
            Cancel
          </button>
          <button type="button" className="btn btn-danger" onClick={onConfirm} disabled={loading}>
            {loading ? "Processing..." : confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
};

export const RiskBadge: React.FC<{ level: string }> = ({ level }) => {
  const upper = (level || "").toUpperCase();
  const cls =
    upper === "CRITICAL" || upper === "HIGH"
      ? "badge-danger"
      : upper === "MODERATE"
      ? "badge-warning"
      : "badge-success";
  return <span className={`badge ${cls}`}>{upper || "N/A"}</span>;
};

export const PaginationBar: React.FC<{
  currentPage: number;
  totalPages: number;
  totalCount: number;
  onPageChange: (page: number) => void;
}> = ({ currentPage, totalPages, totalCount, onPageChange }) => {
  if (totalCount === 0) return null;
  return (
    <div className="pagination-bar">
      <span>
        Page {currentPage} of {Math.max(totalPages, 1)} ({totalCount} records)
      </span>
      <div style={{ display: "flex", gap: "8px" }}>
        <button
          type="button"
          className="btn btn-sm btn-secondary"
          disabled={currentPage <= 1}
          onClick={() => onPageChange(currentPage - 1)}
        >
          Previous
        </button>
        <button
          type="button"
          className="btn btn-sm btn-secondary"
          disabled={currentPage >= totalPages}
          onClick={() => onPageChange(currentPage + 1)}
        >
          Next
        </button>
      </div>
    </div>
  );
};
