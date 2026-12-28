import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { PatientDirectoryPage } from "../pages/PatientDirectoryPage";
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

describe("PatientDirectoryPage", () => {
  it("displays fetched patients and action buttons", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({
      data: {
        count: 1,
        total_pages: 1,
        current_page: 1,
        results: [
          {
            id: "p1",
            patient_code: "PAT-2026-00001",
            full_name: "Aarav Sharma",
            age: 40,
            sex: "MALE",
            blood_group: "O+",
            bmi: 24.5,
            blood_pressure: "120/80",
            status: "ACTIVE",
            is_archived: false,
          },
        ],
      },
    });

    render(
      <MemoryRouter>
        <PatientDirectoryPage />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("PAT-2026-00001")).toBeInTheDocument();
      expect(screen.getByText("Aarav Sharma")).toBeInTheDocument();
    });
    expect(screen.getByRole("link", { name: "View Details" })).toBeInTheDocument();
  });
});
