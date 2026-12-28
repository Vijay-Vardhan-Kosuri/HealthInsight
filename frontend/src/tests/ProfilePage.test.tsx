import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { ProfilePage } from "../pages/ProfilePage";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({
    user: {
      email: "doc@test.local",
      first_name: "Ananya",
      last_name: "Rao",
      phone: "9999999999",
      job_title: "Cardiologist",
      roles: ["doctor"],
      mfa_enabled: false,
    },
    refreshProfile: vi.fn(),
  }),
}));

describe("ProfilePage", () => {
  it("renders Update Profile, Change Password, and Enable MFA buttons", () => {
    render(
      <MemoryRouter>
        <ProfilePage />
      </MemoryRouter>
    );
    expect(screen.getByRole("button", { name: "Update Profile" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Change Password" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Enable MFA" })).toBeInTheDocument();
  });
});
