import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  // The website build on GitHub has no FastAPI server (see src/api.js)
  const pages = mode === 'pages' || Boolean(process.env.GITHUB_ACTIONS)
  return {
    base: pages ? '/Netvison_Ai/' : '/',
    define: { 'import.meta.env.VITE_STATIC': JSON.stringify(pages ? '1' : '0') },
    plugins: [react()],
    server: {
      host: '0.0.0.0',
      port: 5173,
    },
  }
})
