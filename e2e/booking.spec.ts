import { expect, test } from "@playwright/test";

// Uses the real model, and leaves one demo doctor and patient behind.
test("a patient books by chat and sees the token", async ({ page, request }) => {
  const stamp = Date.now();
  const doctor = `Dr. Test ${stamp}`;

  const signedIn = await request.post("/api/auth/admin/login", {
    data: { phone: process.env.ADMIN_PHONE, password: process.env.ADMIN_PASSWORD },
  });
  expect(signedIn.ok(), "admin sign-in failed: run the seed command first").toBeTruthy();
  const added = await request.post("/api/admin/doctors", {
    data: { name: doctor, specialty: "Dermatology", fee: 300 },
  });
  const { id } = await added.json();
  for (let weekday = 0; weekday < 7; weekday++) {
    const schedule = await request.post("/api/admin/schedules", {
      data: { doctor_id: id, weekday, start_time: "09:00", end_time: "17:00", max_tokens: 10 },
    });
    expect(schedule.ok()).toBeTruthy();
  }

  await page.goto("/login", { waitUntil: "networkidle" });
  await page.getByLabel("Name").fill("Test Patient");
  await page.getByLabel("Phone number").fill(`9${String(stamp).slice(-9)}`);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/chat$/);

  await page.getByLabel("Message").fill(`Book an appointment with ${doctor} for tomorrow.`);
  await page.getByRole("button", { name: "Send" }).click();
  const card = page.getByRole("group", { name: "Please confirm" });
  await expect(card).toContainText(doctor);
  const bookings = page.getByRole("complementary");
  await expect(bookings).toContainText("No bookings yet.");

  await card.getByRole("button", { name: "Confirm" }).click();
  await expect(bookings).toContainText("Token 1");
  await expect(bookings).toContainText(doctor);
});
