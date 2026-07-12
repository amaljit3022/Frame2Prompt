import { expect, test } from "@playwright/test";

test("creates a project and enables local video upload", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Frame2Prompt" })).toBeVisible();
  await expect(page.getByText("Your detected scenes will appear here.")).toBeVisible();

  await page.getByLabel("Project name").fill("Browser flow");
  await page.getByRole("button", { name: "Create project" }).click();

  await expect(page.getByRole("status")).toContainText("Project “Browser flow” is ready.");
  await expect(page.getByLabel("Upload authorised local video")).toBeEnabled();
});
