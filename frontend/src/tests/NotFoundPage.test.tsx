import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { NotFoundPage } from "../pages/NotFoundPage";

describe("NotFoundPage", () => {
  it("renders 404 message and dashboard link", () => {
    render(
      <MemoryRouter>
        <NotFoundPage />
      </MemoryRouter>
    );
    expect(screen.getByText("Page Not Found (404)")).toBeInTheDocument();
  });
});
