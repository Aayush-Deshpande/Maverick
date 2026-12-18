import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from 'tailwindcss';
import autoprefixer from 'autoprefixer';

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  css: {
    postcss: {
      plugins: [
        tailwindcss(),
        autoprefixer(),
      ],
    },
  },
  build: {
    target: 'esnext',
    cssCodeSplit: true,
    chunkSizeWarningLimit: 650,
    rollupOptions: {
      output: {
        manualChunks: {
          'three-vendor': ['three'],
          'react-vendor': ['react', 'react/jsx-runtime', 'react-dom', 'zustand', 'lucide-react'],   // jsx-runtime pinned here: left loose it joined the copilot's markdown/d3 libraries and every page preloaded them
        },
      },
    },
  },
  test: {
    exclude: ['e2e/**', 'node_modules/**'],     // e2e/ is Playwright (npm run e2e), not Vitest
  },
  server: {
    port: 5173,
    host: '0.0.0.0'
  },
  preview: {
    port: 5173,
    host: '0.0.0.0'
  }
});
