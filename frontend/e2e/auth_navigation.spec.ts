import { expect, test } from "@playwright/test";

test.describe("Authentication & Role-Based Navigation", () => {
  test("redirects unauthenticated visitors to login page", async ({ page }) => {
    await page.goto("/dashboard");
    await expect(page).toHaveURL(/\/login/);
    await expect(page.getByRole("heading", { name: "HealthInsight" })).toBeVisible();
  });

  test("logs in as doctor and navigates to patient directory", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email Address").fill("doctor@healthinsight.local");
    await page.getByLabel("Password").fill("HealthInsight@2026");
    await page.getByRole("button", { name: "Sign In" }).click();
    await expect(page).toHaveURL(/\/dashboard/);
    await page.getByRole("link", { name: "Patient Directory" }).click();
    await expect(page).toHaveURL(/\/patients/);
  });
});
