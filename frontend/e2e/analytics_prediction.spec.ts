import { expect, test } from "@playwright/test";

test.describe("Analytics Filtering & Prediction Generation", () => {
  test("filters healthcare analytics and generates a diabetes risk prediction", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email Address").fill("doctor@healthinsight.local");
    await page.getByLabel("Password").fill("HealthInsight@2026");
    await page.getByRole("button", { name: "Sign In" }).click();

    await page.getByRole("link", { name: "Healthcare Analytics" }).click();
    await expect(page.getByRole("heading", { name: "Healthcare Analytics" })).toBeVisible();
    await page.getByRole("button", { name: "Apply Filters" }).click();

    await page.getByRole("link", { name: "Risk Prediction" }).click();
    await page.getByRole("button", { name: "Generate Prediction" }).click();
    await expect(page.getByText("Latest Screening Output")).toBeVisible();
  });
});
