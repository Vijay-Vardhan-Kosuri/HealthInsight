import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { RoleManagementPage } from "../pages/RoleManagementPage";
import { apiClient } from "../services/api";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasRole: () => true }),
}));

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), put: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("RoleManagementPage", () => {
  it("renders roles list and Save Permissions button", async () => {
    vi.mocked(apiClient.get).mockImplementation((url: string) => {
      if (url.startsWith("/roles")) {
        return Promise.resolve({
          data: {
            results: [
              { id: "r1", code: "doctor", name: "Doctor", description: "Clinician", user_count: 2, permissions: [] },
            ],
          },
        });
      }
      return Promise.resolve({
        data: { results: [{ id: "p1", code: "patients.view", name: "View Patients", module: "patients" }] },
      });
    });
    render(
      <MemoryRouter>
        <RoleManagementPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Save Permissions" })).toBeInTheDocument();
    });
  });
});
