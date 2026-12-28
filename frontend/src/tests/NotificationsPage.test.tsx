import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { NotificationsPage } from "../pages/NotificationsPage";
import { apiClient } from "../services/api";

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), post: vi.fn(), delete: vi.fn() },
  extractApiError: (e: unknown) => String(e),
}));

describe("NotificationsPage", () => {
  it("renders Mark as Read, Archive, and Delete buttons", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({
      data: {
        results: [
          {
            id: "n1",
            title: "Lab Alert",
            message: "Review needed",
            category: "PATIENT",
            status: "UNREAD",
            created_at: "2026-12-28T10:00:00Z",
          },
        ],
      },
    });
    render(
      <MemoryRouter>
        <NotificationsPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Mark as Read" })).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Archive" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Delete" })).toBeInTheDocument();
  });
});
