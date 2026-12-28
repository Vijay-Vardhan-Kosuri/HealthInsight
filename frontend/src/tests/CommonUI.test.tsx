import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import {
  ConfirmModal,
  EmptyState,
  ErrorAlert,
  LoadingState,
  PaginationBar,
  RiskBadge,
  SuccessAlert,
} from "../components/CommonUI";

describe("CommonUI components", () => {
  it("renders loading, empty, error, and success states", () => {
    render(
      <div>
        <LoadingState message="Fetching patients" />
        <EmptyState title="No Records" description="Try another filter" />
        <ErrorAlert message="Failed to load" />
        <SuccessAlert message="Saved!" />
      </div>
    );
    expect(screen.getByText("Fetching patients")).toBeInTheDocument();
    expect(screen.getByText("No Records")).toBeInTheDocument();
    expect(screen.getByText("Failed to load")).toBeInTheDocument();
    expect(screen.getByText("Saved!")).toBeInTheDocument();
  });

  it("handles ConfirmModal confirm and cancel buttons", () => {
    const onConfirm = vi.fn();
    const onCancel = vi.fn();
    render(
      <ConfirmModal
        open={true}
        title="Archive Patient"
        message="Proceed?"
        onConfirm={onConfirm}
        onCancel={onCancel}
      />
    );
    fireEvent.click(screen.getByRole("button", { name: "Confirm" }));
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
    expect(onConfirm).toHaveBeenCalledTimes(1);
    expect(onCancel).toHaveBeenCalledTimes(1);
  });

  it("renders RiskBadge and PaginationBar", () => {
    const onPageChange = vi.fn();
    render(
      <div>
        <RiskBadge level="HIGH" />
        <PaginationBar currentPage={2} totalPages={5} totalCount={95} onPageChange={onPageChange} />
      </div>
    );
    expect(screen.getByText("HIGH")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Next" }));
    expect(onPageChange).toHaveBeenCalledWith(3);
  });
});
