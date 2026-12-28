import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { ForgotPasswordPage } from "../pages/ForgotPasswordPage";

describe("ForgotPasswordPage", () => {
  it("renders password reset request form", () => {
    render(
      <MemoryRouter>
        <ForgotPasswordPage />
      </MemoryRouter>
    );
    expect(screen.getByRole("heading", { name: "Reset Password" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Send Reset Instructions" })).toBeInTheDocument();
  });
});
