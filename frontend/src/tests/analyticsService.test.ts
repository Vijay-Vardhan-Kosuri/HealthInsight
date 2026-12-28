import { describe, expect, it, vi } from "vitest";
import { apiClient } from "../services/api";
import { analyticsService } from "../services/analyticsService";

vi.mock("../services/api", () => ({ apiClient: { get: vi.fn() } }));

describe("analyticsService", () => {
  it("fetches dashboard analytics with query params", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({ data: { kpis: {} } });
    await analyticsService.getDashboard({ department: "d1" });
    expect(apiClient.get).toHaveBeenCalledWith("/analytics/dashboard/", { params: { department: "d1" } });
  });
});
