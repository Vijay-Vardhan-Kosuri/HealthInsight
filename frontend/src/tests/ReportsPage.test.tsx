import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { ReportsPage } from "../pages/ReportsPage";
import { apiClient } from "../services/api";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({
    hasRole: () => true,
  }),
}));

vi.mock("../services/api", () => ({
  apiClient: {
    get: vi.fn(),
    post: vi.fn(),
    delete: vi.fn(),
  },
  extractApiError: (e: unknown) => String(e),
}));

describe("ReportsPage", () => {
  it("renders report generation form and download button", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({
      data: {
        results: [
          {
            id: "r1",
            title: "Healthcare Analytics Report",
            report_type: "HEALTHCARE_ANALYTICS",
            export_format: "PDF",
            generated_by_name: "Admin",
            created_at: "2026-12-28T10:00:00Z",
          },
        ],
      },
    });
    render(
      <MemoryRouter>
        <ReportsPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getAllByText("Healthcare Analytics Report").length).toBeGreaterThan(0);
    });
    expect(screen.getByRole("button", { name: "Generate Report" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Download Report" })).toBeInTheDocument();
  });
});
