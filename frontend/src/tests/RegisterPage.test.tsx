import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { RegisterPage } from "../pages/RegisterPage";

describe("RegisterPage", () => {
  it("validates password mismatch before submitting", () => {
    render(
      <MemoryRouter>
        <RegisterPage />
      </MemoryRouter>
    );
    fireEvent.change(screen.getByLabelText("First Name"), { target: { value: "Asha" } });
    fireEvent.change(screen.getByLabelText("Last Name"), { target: { value: "Rao" } });
    fireEvent.change(screen.getByLabelText("Email"), { target: { value: "asha@test.local" } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "Password123!" } });
    fireEvent.change(screen.getByLabelText("Confirm Password"), { target: { value: "Mismatch123!" } });
    fireEvent.click(screen.getByRole("button", { name: "Register" }));
    expect(screen.getByText("Passwords do not match.")).toBeInTheDocument();
  });
});
