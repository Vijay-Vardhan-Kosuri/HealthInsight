import { expect, test } from "@playwright/test";

test.describe("Report Generation Workflow", () => {
  test("hospital admin can generate a healthcare analytics PDF report", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email Address").fill("admin@healthinsight.local");
    await page.getByLabel("Password").fill("HealthInsight@2026");
    await page.getByRole("button", { name: "Sign In" }).click();

    await page.getByRole("link", { name: "Reports" }).click();
    await page.getByRole("button", { name: "Generate Report" }).click();
    await expect(page.getByText("Generated HEALTHCARE_ANALYTICS")).toBeVisible();
  });
});
