import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { RiskPredictionPage } from "../pages/RiskPredictionPage";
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
  },
  extractApiError: (e: unknown) => String(e),
}));

describe("RiskPredictionPage", () => {
  it("renders clinical safety warning and Generate Prediction button", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({ data: { results: [] } });
    render(
      <MemoryRouter>
        <RiskPredictionPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByText(/Clinical Safety Notice/i)).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Generate Prediction" })).toBeInTheDocument();
  });
});
