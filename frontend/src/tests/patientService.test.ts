import { describe, expect, it, vi } from "vitest";
import { apiClient } from "../services/api";
import { patientService } from "../services/patientService";

vi.mock("../services/api", () => ({
  apiClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn() },
}));

describe("patientService", () => {
  it("calls archive endpoint for patient id", async () => {
    vi.mocked(apiClient.post).mockResolvedValue({ data: { is_archived: true } });
    await patientService.archive("pat-123");
    expect(apiClient.post).toHaveBeenCalledWith("/patients/pat-123/archive/");
  });
});
