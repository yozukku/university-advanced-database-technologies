import { defineConfig } from 'vite'

export default defineConfig({
  optimizeDeps: {
    exclude: ['maplibre-gl'],
  },
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': process.env.APP_BACKEND_ORIGIN ?? 'http://127.0.0.1:8080',
    },
  },
})
