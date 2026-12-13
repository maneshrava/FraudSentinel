import { defineConfig, devices } from '@playwright/test'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const configDirectory = path.dirname(fileURLToPath(import.meta.url))
const projectRoot = path.resolve(configDirectory, '..')
const testDatabasePath = path.join(projectRoot, 'runtime-data', 'phase20-test.db')
const testDatabaseUrl =
  process.env.FRAUD_TEST_DATABASE_URL ||
  `sqlite:///${testDatabasePath.replace(/\\/g, '/')}`
const pythonExe =
  process.env.PYTHON_EXE ||
  path.join(projectRoot, '.venv', 'Scripts', 'python.exe')
const backendUrl =
  process.env.PLAYWRIGHT_BACKEND_URL || 'http://127.0.0.1:8000'
const frontendUrl =
  process.env.PLAYWRIGHT_FRONTEND_URL || 'http://127.0.0.1:3000'

export default defineConfig({
  testDir: './tests/e2e',
  globalSetup: './tests/globalSetup.ts',
  fullyParallel: false,
  workers: 1,
  timeout: 30_000,
  expect: { timeout: 8_000 },
  reporter: [['line']],
  use: {
    baseURL: frontendUrl,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  webServer: [
    {
      command:
        `powershell.exe -NoProfile -Command "Remove-Item -LiteralPath '${testDatabasePath}' -Force -ErrorAction SilentlyContinue; $env:FRAUD_DATABASE_URL='${testDatabaseUrl}'; & '${pythonExe}' -m uvicorn src.fraud_detection.api.main:app --host 127.0.0.1 --port 8000"`,
      cwd: projectRoot,
      url: `${backendUrl}/api/v1/health`,
      reuseExistingServer: false,
      timeout: 120_000,
    },
    {
      command: 'npm run dev -- --host 127.0.0.1',
      cwd: configDirectory,
      url: frontendUrl,
      reuseExistingServer: false,
      timeout: 120_000,
    },
  ],
})
