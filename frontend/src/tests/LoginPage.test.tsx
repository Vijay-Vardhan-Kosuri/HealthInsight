import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { LoginPage } from "../pages/LoginPage";

const mockLogin = vi.fn();

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({
    login: mockLogin,
    user: null,
    loading: false,
    isAuthenticated: false,
  }),
}));

describe("LoginPage", () => {
  it("submits credentials via Sign In button", async () => {
    mockLogin.mockResolvedValue({ mfaRequired: false });
    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );
    fireEvent.change(screen.getByLabelText("Email Address"), {
      target: { value: "doctor@healthinsight.local" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "HealthInsight@2026" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Sign In" }));
    await waitFor(() => {
      expect(mockLogin).toHaveBeenCalledWith("doctor@healthinsight.local", "HealthInsight@2026", "");
    });
  });
});
