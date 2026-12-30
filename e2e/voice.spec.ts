import { expect, test } from "@playwright/test";

// A real call: needs the voice worker running and uses LiveKit credit, so it is off by default.
test.skip(!process.env.E2E_VOICE, "set E2E_VOICE=1 to run");

test.use({
  permissions: ["microphone"],
  launchOptions: {
    args: ["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"],
  },
});

test("a patient starts, mutes and ends a voice call", async ({ page }) => {
  await page.goto("/login", { waitUntil: "networkidle" });
  await page.getByLabel("Name").fill("Voice Patient");
  await page.getByLabel("Phone number").fill(`8${String(Date.now()).slice(-9)}`);
  await page.getByRole("button", { name: "Sign in" }).click();

  await page.getByRole("button", { name: "Talk to the assistant" }).click();
  const panel = page.getByRole("group", { name: "Voice assistant" });
  await expect(panel).toContainText("Your voice is sent to LiveKit");
  await panel.getByRole("button", { name: "Start call" }).click();
  await expect(panel).toContainText("Assistant: Hello, this is the CareQueue voice assistant.");

  await panel.getByRole("button", { name: "Mute" }).click();
  await expect(panel.getByRole("button", { name: "Unmute" })).toBeVisible();
  await panel.getByRole("button", { name: "End call" }).click();
  await expect(panel.getByRole("button", { name: "Start call" })).toBeVisible();
  await expect(page.locator("body > audio")).toHaveCount(0);
});
