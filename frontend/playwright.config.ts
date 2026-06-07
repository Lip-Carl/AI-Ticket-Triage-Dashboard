import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  timeout: 45_000,
  expect: {
    timeout: 10_000,
  },
  use: {
    baseURL: "http://127.0.0.1:5174",
    trace: "on-first-retry",
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
  webServer: [
    {
      command:
        "powershell -NoProfile -Command \"$env:AI_MODE='mock'; $env:DATABASE_URL='sqlite:///./e2e.db'; $env:CORS_ORIGINS='http://127.0.0.1:5174,http://localhost:5174'; Remove-Item .\\e2e.db -ErrorAction SilentlyContinue; python -m uvicorn app.main:app --host 127.0.0.1 --port 8010\"",
      cwd: "../backend",
      url: "http://127.0.0.1:8010/health",
      reuseExistingServer: false,
      timeout: 30_000,
    },
    {
      command: "npm run dev -- --host 127.0.0.1 --port 5174",
      cwd: ".",
      url: "http://127.0.0.1:5174",
      reuseExistingServer: false,
      timeout: 30_000,
      env: {
        VITE_API_URL: "http://127.0.0.1:8010",
      },
    },
  ],
});
