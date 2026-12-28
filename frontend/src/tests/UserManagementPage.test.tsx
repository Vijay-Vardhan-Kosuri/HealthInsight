import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { UserManagementPage } from "../pages/UserManagementPage";
import { apiClient } from "../services/api";

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), post: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("UserManagementPage", () => {
  it("renders Create User and Deactivate User buttons", async () => {
    vi.mocked(apiClient.get).mockImplementation((url: string) => {
      if (url.startsWith("/roles")) {
        return Promise.resolve({ data: { results: [{ id: "r1", code: "doctor", name: "Doctor" }] } });
      }
      return Promise.resolve({
        data: {
          results: [
            { id: "u1", full_name: "Dr. Rao", email: "doc@test.local", roles: ["doctor"], is_active: true },
          ],
        },
      });
    });
    render(
      <MemoryRouter>
        <UserManagementPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByRole("button", { name: "+ Create User" })).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Deactivate User" })).toBeInTheDocument();
  });
});
