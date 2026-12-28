import { act, renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { usePagination } from "../hooks/usePagination";

describe("usePagination", () => {
  it("updates pagination metadata", () => {
    const { result } = renderHook(() => usePagination(1));
    act(() => {
      result.current.updateMeta(2, 5, 100);
    });
    expect(result.current.page).toBe(2);
    expect(result.current.totalPages).toBe(5);
    expect(result.current.totalCount).toBe(100);
  });
});
