import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { PatientRegistrationPage } from "../pages/PatientRegistrationPage";
import { apiClient } from "../services/api";

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), post: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("PatientRegistrationPage", () => {
  it("renders Save Patient and Cancel buttons", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({ data: { results: [] } });
    render(
      <MemoryRouter>
        <PatientRegistrationPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Save Patient" })).toBeInTheDocument();
    });
    expect(screen.getAllByRole("button", { name: "Cancel" }).length).toBeGreaterThan(0);
  });
});
