import { describe, expect, it } from "vitest";
import { isStrongPassword, isValidEmail, isWithinRange } from "../utils/validators";

describe("validators", () => {
  it("validates email, password strength, and numeric bounds", () => {
    expect(isValidEmail("doctor@healthinsight.local")).toBe(true);
    expect(isValidEmail("invalid-email")).toBe(false);
    expect(isStrongPassword("HealthInsight@2026")).toBe(true);
    expect(isStrongPassword("short")).toBe(false);
    expect(isWithinRange(120, 50, 300)).toBe(true);
    expect(isWithinRange(400, 50, 300)).toBe(false);
  });
});
