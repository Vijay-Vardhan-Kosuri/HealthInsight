import React from "react";
import { Link } from "react-router-dom";

export const AccessDeniedPage: React.FC = () => (
  <div className="card" style={{ maxWidth: "560px", margin: "40px auto", textAlign: "center" }}>
    <h1 style={{ fontSize: "1.6rem", color: "var(--danger)", marginBottom: "8px" }}>
      Access Denied (403)
    </h1>
    <p style={{ color: "var(--text-secondary)", marginBottom: "18px" }}>
      Your assigned role does not have permission to view this resource. This attempt has been
      logged for security compliance.
    </p>
    <Link to="/dashboard" className="btn btn-primary">
      Return to Dashboard
    </Link>
  </div>
);
