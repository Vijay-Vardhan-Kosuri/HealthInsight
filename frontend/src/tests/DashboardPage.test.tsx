import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { DashboardPage } from "../pages/DashboardPage";
import { apiClient } from "../services/api";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({
    user: { full_name: "Dr. Rao" },
    hasRole: (r: string) => r === "doctor",
  }),
}));

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("DashboardPage", () => {
  it("renders KPI cards from analytics API", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({
      data: {
        kpis: {
          total_patients: 40,
          active_patients: 38,
          new_registrations_30d: 12,
          average_bmi: 26.4,
          diabetes_prevalence_pct: 22.5,
          high_risk_patients: 7,
        },
        age_distribution: [],
        gender_distribution: [],
        disease_prevalence: [],
        visit_trends: [],
      },
    });
    render(
      <MemoryRouter>
        <DashboardPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByText("40")).toBeInTheDocument();
      expect(screen.getByText("22.5%")).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Refresh Dashboard" })).toBeInTheDocument();
  });
});
