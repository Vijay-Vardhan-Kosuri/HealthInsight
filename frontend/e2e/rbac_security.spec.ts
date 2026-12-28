import { expect, test } from "@playwright/test";

test.describe("Reports & Unauthorized Access Prevention", () => {
  test("patient role is blocked from administrative pages", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email Address").fill("patient@healthinsight.local");
    await page.getByLabel("Password").fill("HealthInsight@2026");
    await page.getByRole("button", { name: "Sign In" }).click();
    await expect(page).toHaveURL(/\/dashboard/);

    await page.goto("/users");
    await expect(page).toHaveURL(/\/access-denied/);
    await expect(page.getByText("Access Denied (403)")).toBeVisible();
  });
});
