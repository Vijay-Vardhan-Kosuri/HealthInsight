import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { ProtectedRoute } from "../routes/ProtectedRoute";

let mockAuthState = {
  isAuthenticated: false,
  loading: false,
  hasRole: () => false,
};

vi.mock("../context/AuthContext", () => ({
  useAuth: () => mockAuthState,
}));

describe("ProtectedRoute", () => {
  it("redirects unauthenticated users to /login", () => {
    mockAuthState = { isAuthenticated: false, loading: false, hasRole: () => false };
    render(
      <MemoryRouter initialEntries={["/dashboard"]}>
        <Routes>
          <Route path="/login" element={<div>Login View</div>} />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <div>Dashboard</div>
              </ProtectedRoute>
            }
          />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText("Login View")).toBeInTheDocument();
  });

  it("redirects unauthorized role to /access-denied", () => {
    mockAuthState = { isAuthenticated: true, loading: false, hasRole: () => false };
    render(
      <MemoryRouter initialEntries={["/users"]}>
        <Routes>
          <Route path="/access-denied" element={<div>Access Denied View</div>} />
          <Route
            path="/users"
            element={
              <ProtectedRoute allowedRoles={["super_admin"]}>
                <div>Users</div>
              </ProtectedRoute>
            }
          />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText("Access Denied View")).toBeInTheDocument();
  });
});
