import { fileURLToPath, URL } from 'node:url'
import fs from 'node:fs'
import path from 'node:path'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'


const certDir = path.resolve('C:\\LeangTalk\\certs')

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
  ],
  server: {
    https: {
      key: fs.readFileSync(path.join(certDir, 'key.pem')),
      cert: fs.readFileSync(path.join(certDir, 'cert.pem')),
    },
    host: '0.0.0.0',
    port: 5173,
    proxy: {
      // The backend is Django's `manage.py runserver` (plain HTTP) on :8000.
      // Proxy same-origin paths so the HTTPS frontend never makes a
      // cross-scheme (mixed-content) request to it.
      '/api': { target: 'http://localhost:8000', changeOrigin: true, secure: false },
      '/media': { target: 'http://localhost:8000', changeOrigin: true, secure: false },
      '/static': { target: 'http://localhost:8000', changeOrigin: true, secure: false },
      '/ws': { target: 'http://localhost:8000', changeOrigin: true, secure: false, ws: true },
    },
  },
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
})
