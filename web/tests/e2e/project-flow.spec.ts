import { expect, test } from "@playwright/test";
import path from "path";

test("creates a project and enables local video upload", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Frame2Prompt" })).toBeVisible();
  await expect(page.getByText("Your detected scenes will appear here.")).toBeVisible();
  await expect(page.getByRole("button", { name: "Choose video" })).toBeDisabled();

  await page.getByLabel("Project name").fill("Browser flow");
  await page.getByRole("button", { name: "Create project" }).click();

  await expect(page.getByRole("status")).toContainText("Project “Browser flow” is ready.");
  const video = page.getByLabel("Upload authorised local video");
  await expect(video).toBeEnabled();
  await expect(page.getByRole("button", { name: "Choose video" })).toBeEnabled();
  await video.setInputFiles(path.resolve(__dirname, "../../../tests/fixtures/scene-cut.mp4"));

  await expect(page.getByRole("status")).toContainText(/scene\(s\) detected/, {
    timeout: 30_000,
  });
  await expect(page.getByText("Keyframe extracted").first()).toBeVisible();
  await expect(page.getByRole("img", { name: /Representative frame for/ })).toBeVisible();
  await expect(page.getByRole("img", { name: /Representative frame for/ })).toHaveAttribute(
    "src",
    /scenes\/.+\/keyframe$/,
  );
  await expect(page.getByLabel("Palette")).not.toHaveValue("");
  await expect(page.getByLabel("Lighting")).not.toHaveValue("");
  await page.getByLabel("Attach reference photo").setInputFiles(
    path.resolve(__dirname, "../../../tests/fixtures/reference-blue.png"),
  );
  await expect(page.getByRole("status")).toContainText("Reference photo attached locally");
  await page.getByLabel("Scene summary").fill("A minimal two-colour cinematic scene");
  await page.getByRole("button", { name: "Save & compile generic cinematic prompt" }).click();
  await expect(page.getByRole("status")).toContainText("Prompt v1 compiled locally.");
  await expect(page.getByRole("heading", { name: "Compiled prompt asset" })).toBeVisible();
  await expect(page.getByLabel("Primary prompt")).toHaveValue(/two-colour cinematic scene/);
  await expect(page.getByText(/First frame: A user-owned reference photo is attached locally/)).toBeVisible();
  await expect(page.getByRole("link", { name: "Download JSON" })).toHaveAttribute(
    "href",
    /export\.json$/,
  );
  await expect(page.getByRole("link", { name: "Download Markdown" })).toHaveAttribute(
    "href",
    /export\.md$/,
  );
});
