import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { DataExplorationPage } from "../pages/DataExplorationPage";
import { apiClient } from "../services/api";

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), post: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("DataExplorationPage", () => {
  it("renders Upload Dataset and Run Analysis buttons", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({
      data: {
        results: [
          { id: "d1", name: "Cohort CSV", row_count: 100, column_count: 8, is_validated: true, status: "VALIDATED" },
        ],
      },
    });
    render(
      <MemoryRouter>
        <DataExplorationPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Upload Dataset" })).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Run Analysis" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Validate Dataset" })).toBeInTheDocument();
  });
});
