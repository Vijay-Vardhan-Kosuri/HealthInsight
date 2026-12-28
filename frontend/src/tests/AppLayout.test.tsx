import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { AppLayout } from "../layouts/AppLayout";
import { apiClient } from "../services/api";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({
    user: { full_name: "Super Admin", email: "super@test.local", roles: ["super_admin"], organization_name: "Metro General" },
    logout: vi.fn(),
    hasRole: () => true,
  }),
}));

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn() },
}));

describe("AppLayout", () => {
  it("renders sidebar navigation and Logout button", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({ data: { unread_count: 2 } });
    render(
      <MemoryRouter>
        <AppLayout />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByText("HealthInsight")).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: /Logout/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Patient Directory/i })).toBeInTheDocument();
  });
});
