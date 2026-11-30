import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
// Dev server forwards /api to FastAPI (CORS is also enabled on the backend). Override with VITE_API_URL.
export default defineConfig({
  plugins: [react()],
  server: { proxy: { '/api': { target: process.env.BACKEND_URL || 'http://localhost:8000', changeOrigin: true } } },
})
