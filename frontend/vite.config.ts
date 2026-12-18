import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// En développement, /api est relayé vers l'API FastAPI (make api).
const apiTarget = process.env.VITE_API_PROXY ?? 'http://localhost:8000'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { '/api': { target: apiTarget, changeOrigin: true } },
  },
  test: {
    include: ['src/**/*.test.{ts,tsx}'], // e2e/ appartient à Playwright
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./src/test-setup.ts'],
  },
})
