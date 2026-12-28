import { renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { useDebounce } from "../hooks/useDebounce";

describe("useDebounce", () => {
  it("returns initial value immediately", () => {
    const { result } = renderHook(() => useDebounce("diabetes", 200));
    expect(result.current).toBe("diabetes");
  });
});
