import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { SettingsPage } from "../pages/SettingsPage";
import { apiClient } from "../services/api";

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), post: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("SettingsPage", () => {
  it("renders database status and Save Settings button", async () => {
    vi.mocked(apiClient.get).mockImplementation((url: string) => {
      if (url.includes("system-overview")) {
        return Promise.resolve({
          data: {
            database_status: "CONNECTED",
            database_engine: "postgresql",
            users: { total: 5, active: 5 },
            production_models: 4,
            ml_versions_total: 4,
            audit_logs_total: 12,
          },
        });
      }
      return Promise.resolve({ data: { results: [] } });
    });
    render(
      <MemoryRouter>
        <SettingsPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByText(/CONNECTED/i)).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Save Settings" })).toBeInTheDocument();
  });
});
