export function calculateBMI(heightCm: number, weightKg: number): number | null {
  if (!heightCm || !weightKg || heightCm <= 0 || weightKg <= 0) return null;
  const heightM = heightCm / 100;
  return Number((weightKg / (heightM * heightM)).toFixed(2));
}

export function classifyBMI(bmi: number | null): string {
  if (bmi === null) return "Unknown";
  if (bmi < 18.5) return "Underweight";
  if (bmi < 25) return "Normal";
  if (bmi < 30) return "Overweight";
  return "Obese";
}

export function calculateMAP(systolicBp: number, diastolicBp: number): number {
  return Number(((systolicBp + 2 * diastolicBp) / 3).toFixed(1));
}

export function classifyBloodPressure(systolicBp: number, diastolicBp: number): string {
  if (systolicBp > 180 || diastolicBp > 120) return "Hypertensive Crisis";
  if (systolicBp >= 140 || diastolicBp >= 90) return "Stage 2 Hypertension";
  if (systolicBp >= 130 || diastolicBp >= 80) return "Stage 1 Hypertension";
  if (systolicBp >= 120 && diastolicBp < 80) return "Elevated";
  return "Normal";
}
