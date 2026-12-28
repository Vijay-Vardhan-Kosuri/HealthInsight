import { describe, expect, it, vi } from "vitest";
import { apiClient } from "../services/api";
import { authService } from "../services/authService";

vi.mock("../services/api", () => ({
  apiClient: { post: vi.fn(), get: vi.fn(), patch: vi.fn() },
}));

describe("authService", () => {
  it("calls login endpoint with credentials", async () => {
    vi.mocked(apiClient.post).mockResolvedValue({ data: { access: "tok" } });
    await authService.login("a@b.com", "secret");
    expect(apiClient.post).toHaveBeenCalledWith("/auth/login/", {
      email: "a@b.com",
      password: "secret",
      otp_code: "",
    });
  });
});
