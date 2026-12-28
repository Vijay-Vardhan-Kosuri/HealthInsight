import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { ModelPerformancePage } from "../pages/ModelPerformancePage";
import { apiClient } from "../services/api";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasRole: () => true }),
}));

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), post: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("ModelPerformancePage", () => {
  it("renders model training and version activation controls", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({
      data: [
        {
          id: "mv1",
          disease_type: "DIABETES",
          algorithm: "random_forest",
          version: "v1.0",
          is_production: false,
          metrics: { accuracy: 0.85, precision: 0.82, recall: 0.8, roc_auc: 0.89, f1_score: 0.81 },
        },
      ],
    });
    render(
      <MemoryRouter>
        <ModelPerformancePage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Train & Evaluate Model" })).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Activate" })).toBeInTheDocument();
  });
});
