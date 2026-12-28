import { describe, expect, it, vi } from "vitest";
import { apiClient } from "../services/api";
import { edaService } from "../services/edaService";

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), post: vi.fn() },
}));

describe("edaService", () => {
  it("calls compare-datasets endpoint", async () => {
    vi.mocked(apiClient.post).mockResolvedValue({ data: { comparisons: [] } });
    await edaService.compareDatasets("d1", "d2");
    expect(apiClient.post).toHaveBeenCalledWith("/eda/compare-datasets/", {
      dataset_1_id: "d1",
      dataset_2_id: "d2",
    });
  });
});
