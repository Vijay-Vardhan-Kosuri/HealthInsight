import { describe, expect, it, vi } from "vitest";
import { apiClient } from "../services/api";
import { reportService } from "../services/reportService";

vi.mock("../services/api", () => ({ apiClient: { get: vi.fn(), post: vi.fn(), delete: vi.fn() } }));

describe("reportService", () => {
  it("calls generate report endpoint", async () => {
    vi.mocked(apiClient.post).mockResolvedValue({ data: { id: "r1" } });
    await reportService.generate({ report_type: "ML_EVALUATION", export_format: "CSV" });
    expect(apiClient.post).toHaveBeenCalledWith("/reports/generate/", {
      report_type: "ML_EVALUATION",
      export_format: "CSV",
    });
  });
});
