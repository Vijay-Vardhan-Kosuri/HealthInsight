import { describe, expect, it, vi } from "vitest";
import { apiClient } from "../services/api";
import { clinicalService } from "../services/clinicalService";

vi.mock("../services/api", () => ({ apiClient: { get: vi.fn(), post: vi.fn() } }));

describe("clinicalService", () => {
  it("lists observations for a patient", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({ data: { results: [] } });
    await clinicalService.listObservations("p1");
    expect(apiClient.get).toHaveBeenCalledWith("/clinical-observations/?patient=p1");
  });
});
