import { describe, expect, it, vi } from "vitest";
import { apiClient } from "../services/api";
import { predictionService } from "../services/predictionService";

vi.mock("../services/api", () => ({ apiClient: { get: vi.fn(), post: vi.fn() } }));

describe("predictionService", () => {
  it("submits risk prediction request", async () => {
    vi.mocked(apiClient.post).mockResolvedValue({ data: { risk_category: "LOW" } });
    await predictionService.run({ disease_type: "DIABETES", features: { age: 40 } });
    expect(apiClient.post).toHaveBeenCalledWith("/predictions/run/", {
      disease_type: "DIABETES",
      features: { age: 40 },
    });
  });
});
