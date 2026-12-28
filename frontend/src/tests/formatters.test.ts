import { describe, expect, it } from "vitest";
import { formatDate, formatPercent } from "../utils/formatters";

describe("formatters", () => {
  it("formats percentages and dates safely", () => {
    expect(formatPercent(0.845, 1)).toBe("84.5%");
    expect(formatPercent(null)).toBe("—");
    expect(formatDate("2026-12-28T10:00:00Z")).not.toBe("—");
    expect(formatDate(null)).toBe("—");
  });
});
