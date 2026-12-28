import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { RiskMonitoringPage } from "../pages/RiskMonitoringPage";
import { apiClient } from "../services/api";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasRole: () => true }),
}));

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), post: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("RiskMonitoringPage", () => {
  it("renders risk monitoring records and Mark Reviewed button", async () => {
    vi.mocked(apiClient.get).mockImplementation((url: string) => {
      if (url.includes("summary")) {
        return Promise.resolve({ data: { total_records: 1, pending_reviews: 1 } });
      }
      return Promise.resolve({
        data: {
          results: [
            {
              id: "rm1",
              patient_code: "PAT-1",
              patient_name: "Aarav",
              disease_type: "DIABETES",
              risk_level: "HIGH",
              risk_score: 0.72,
              requires_review: true,
              recorded_at: "2026-12-28T10:00:00Z",
            },
          ],
        },
      });
    });
    render(
      <MemoryRouter>
        <RiskMonitoringPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Mark Reviewed" })).toBeInTheDocument();
    });
  });
});
