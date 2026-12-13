import { spawnSync } from 'node:child_process'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

export default async function globalSetup() {
  const setupDirectory = path.dirname(fileURLToPath(import.meta.url))
  const projectRoot = path.resolve(setupDirectory, '../..')
  const script = path.resolve(setupDirectory, 'phase20_setup.py')
  const pythonExe =
    process.env.PYTHON_EXE ||
    path.join(projectRoot, '.venv', 'Scripts', 'python.exe')
  const testDatabaseUrl =
    process.env.FRAUD_TEST_DATABASE_URL ||
    `sqlite:///${path.join(projectRoot, 'runtime-data', 'phase20-test.db').replace(/\\/g, '/')}`
  const result = spawnSync(
    pythonExe,
    [script],
    {
      cwd: projectRoot,
      encoding: 'utf-8',
      env: {
        ...process.env,
        FRAUD_DATABASE_URL: testDatabaseUrl,
      },
    },
  )
  if (result.status !== 0) {
    throw new Error(`Phase 20 setup failed:\n${result.stdout}\n${result.stderr}`)
  }
  process.stdout.write(result.stdout)
}
