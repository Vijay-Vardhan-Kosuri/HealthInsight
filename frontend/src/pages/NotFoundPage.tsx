import React from "react";
import { Link } from "react-router-dom";

export const NotFoundPage: React.FC = () => (
  <div className="card" style={{ maxWidth: "560px", margin: "40px auto", textAlign: "center" }}>
    <h1 style={{ fontSize: "1.6rem", marginBottom: "8px" }}>Page Not Found (404)</h1>
    <p style={{ color: "var(--text-secondary)", marginBottom: "18px" }}>
      The requested HealthInsight page does not exist or has moved.
    </p>
    <Link to="/dashboard" className="btn btn-primary">
      Return to Dashboard
    </Link>
  </div>
);
