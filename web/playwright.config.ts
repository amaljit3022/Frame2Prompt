import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  fullyParallel: false,
  use: { baseURL: "http://127.0.0.1:40124", trace: "retain-on-failure" },
  webServer: [
    {
      command: "python -m uvicorn frame2prompt.main:app --host 127.0.0.1 --port 40123",
      cwd: "..",
      env: {
        FRAME2PROMPT_CORS_ORIGINS:
          "http://127.0.0.1:3000,http://localhost:3000,http://127.0.0.1:40124",
        FRAME2PROMPT_STORAGE_ROOT: ".e2e-data",
      },
      url: "http://127.0.0.1:40123/health",
      reuseExistingServer: false,
    },
    {
      command: "npm run dev -- --port 40124",
      env: { NEXT_PUBLIC_API_URL: "http://127.0.0.1:40123" },
      url: "http://127.0.0.1:40124",
      reuseExistingServer: false,
    },
  ],
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
});
