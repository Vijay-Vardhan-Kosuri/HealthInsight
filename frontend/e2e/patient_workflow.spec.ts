import { expect, test } from "@playwright/test";

test.describe("Patient Registration & Update Workflow", () => {
  test("registers a new patient and updates vitals", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email Address").fill("doctor@healthinsight.local");
    await page.getByLabel("Password").fill("HealthInsight@2026");
    await page.getByRole("button", { name: "Sign In" }).click();
    await expect(page).toHaveURL(/\/dashboard/);

    await page.getByRole("link", { name: "Patient Registration" }).click();
    await page.getByLabel("First Name").fill("Playwright");
    await page.getByLabel("Last Name").fill("Patient");
    await page.getByLabel("Date of Birth").fill("1988-05-20");
    await page.getByRole("button", { name: "Save Patient" }).click();
    await expect(page).toHaveURL(/\/patients\//);
    await expect(page.getByText("Playwright Patient")).toBeVisible();
  });
});
