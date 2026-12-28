import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { AuditLogsPage } from "../pages/AuditLogsPage";
import { apiClient } from "../services/api";

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("AuditLogsPage", () => {
  it("renders audit logs table and Export Audit CSV button", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({
      data: {
        count: 1,
        current_page: 1,
        total_pages: 1,
        results: [
          {
            id: "a1",
            timestamp: "2026-12-28T10:00:00Z",
            user_email: "admin@test.local",
            action: "USER_LOGIN",
            resource_type: "Auth",
            resource_id: "u1",
            outcome: "SUCCESS",
            ip_address: "127.0.0.1",
          },
        ],
      },
    });
    render(
      <MemoryRouter>
        <AuditLogsPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByText("USER_LOGIN")).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Export Audit CSV" })).toBeInTheDocument();
  });
});
