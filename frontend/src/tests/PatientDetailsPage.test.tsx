import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { PatientDetailsPage } from "../pages/PatientDetailsPage";
import { apiClient } from "../services/api";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasRole: () => true }),
}));

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), patch: vi.fn(), post: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("PatientDetailsPage", () => {
  it("renders patient vitals and Edit Patient button", async () => {
    vi.mocked(apiClient.get).mockImplementation((url: string) => {
      if (url.startsWith("/patients/")) {
        return Promise.resolve({
          data: {
            id: "p1",
            patient_code: "PAT-2026-00001",
            full_name: "Meera Nair",
            age: 36,
            sex: "FEMALE",
            blood_group: "B+",
            bmi: 22.1,
            blood_pressure: "118/76",
            heart_rate: 72,
            status: "ACTIVE",
          },
        });
      }
      return Promise.resolve({ data: { results: [] } });
    });

    render(
      <MemoryRouter initialEntries={["/patients/p1"]}>
        <Routes>
          <Route path="/patients/:id" element={<PatientDetailsPage />} />
        </Routes>
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("Meera Nair")).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Edit Patient" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Generate PDF Summary" })).toBeInTheDocument();
  });
});
