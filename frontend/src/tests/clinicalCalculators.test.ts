import { describe, expect, it } from "vitest";
import {
  calculateBMI,
  calculateMAP,
  classifyBloodPressure,
  classifyBMI,
} from "../utils/clinicalCalculators";

describe("clinicalCalculators", () => {
  it("computes BMI and WHO classification", () => {
    expect(calculateBMI(175, 70)).toBe(22.86);
    expect(classifyBMI(22.86)).toBe("Normal");
    expect(classifyBMI(31.5)).toBe("Obese");
    expect(calculateBMI(0, 70)).toBeNull();
  });

  it("computes MAP and ACC/AHA BP category", () => {
    expect(calculateMAP(120, 80)).toBe(93.3);
    expect(classifyBloodPressure(118, 76)).toBe("Normal");
    expect(classifyBloodPressure(146, 92)).toBe("Stage 2 Hypertension");
  });
});
