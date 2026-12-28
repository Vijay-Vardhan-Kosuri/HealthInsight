import { describe, expect, it, vi } from "vitest";
import { apiClient } from "../services/api";
import { adminService } from "../services/adminService";

vi.mock("../services/api", () => ({ apiClient: { get: vi.fn(), post: vi.fn(), put: vi.fn() } }));

describe("adminService", () => {
  it("calls system-overview endpoint", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({ data: { database_status: "CONNECTED" } });
    await adminService.getSystemOverview();
    expect(apiClient.get).toHaveBeenCalledWith("/settings/system-overview/");
  });
});
