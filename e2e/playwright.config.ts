import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: ".",
  timeout: 180_000, // the dev server compiles pages on first use
  expect: { timeout: 60_000 },
  outputDir: "/tmp/results",
  use: { baseURL: "http://localhost:3000", trace: "retain-on-failure" },
});
