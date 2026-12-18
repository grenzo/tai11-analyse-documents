import { defineConfig } from '@playwright/test'
import { API_PORT, PASSWORD, WEB_PORT } from './e2e/app.ts'

// Parcours critiques sur l'application compilée, l'API, PostgreSQL et le worker d'import ; seul
// le moteur est simulé, pour des réponses stables et sans quota (NF16).
const origin = `http://127.0.0.1:${WEB_PORT}`

export default defineConfig({
  testDir: 'e2e',
  forbidOnly: Boolean(process.env.CI),
  workers: 1, // base et comptes partagés ; l'audit de la page vide passe avant l'import
  retries: 0, // un parcours instable est un défaut, pas un aléa à masquer
  reporter: process.env.CI ? [['github'], ['list'], ['html', { open: 'never' }]] : 'list',
  timeout: 60_000,
  expect: { timeout: 10_000 },
  use: {
    baseURL: origin,
    locale: 'fr-FR',
    timezoneId: 'Europe/Paris',
    contextOptions: { reducedMotion: 'reduce' },
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  webServer: [
    {
      command: 'uv run --frozen python scripts/e2e_server.py',
      cwd: '..',
      url: `http://127.0.0.1:${API_PORT}/api/health`,
      env: { E2E_API_PORT: API_PORT, E2E_PASSWORD: PASSWORD },
      timeout: 120_000,
      gracefulShutdown: { signal: 'SIGTERM', timeout: 10_000 },
    },
    {
      command: `npm run build && npx vite preview --host 127.0.0.1 --port ${WEB_PORT} --strictPort`,
      url: origin,
      env: { VITE_API_PROXY: `http://127.0.0.1:${API_PORT}` },
      timeout: 120_000,
    },
  ],
})
