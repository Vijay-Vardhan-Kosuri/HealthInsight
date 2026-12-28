import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { HealthcareAnalyticsPage } from "../pages/HealthcareAnalyticsPage";
import { apiClient } from "../services/api";

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("HealthcareAnalyticsPage", () => {
  it("renders filter controls and Export CSV button", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({
      data: {
        blood_pressure_distribution: [],
        cardiovascular_risk_distribution: [],
        monthly_patient_growth: [],
        correlation_matrix: [],
      },
    });
    render(
      <MemoryRouter>
        <HealthcareAnalyticsPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Export CSV" })).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Apply Filters" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Reset Filters" })).toBeInTheDocument();
  });
});
