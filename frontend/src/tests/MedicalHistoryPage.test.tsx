import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { MedicalHistoryPage } from "../pages/MedicalHistoryPage";
import { apiClient } from "../services/api";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasRole: () => true }),
}));

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), post: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("MedicalHistoryPage", () => {
  it("renders observation and condition forms", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({
      data: { results: [{ id: "p1", patient_code: "PAT-1", full_name: "Aarav" }] },
    });
    render(
      <MemoryRouter>
        <MedicalHistoryPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Save Observation" })).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Add Condition" })).toBeInTheDocument();
  });
});
