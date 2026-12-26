import { createHash } from 'node:crypto';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from 'tailwindcss';
import autoprefixer from 'autoprefixer';

// One hash over all model files: part of every model address (src/utils/modelUrl.ts), because models are cached for a year
const MODELS = fileURLToPath(new URL('./public/models', import.meta.url));
const modelVersion = () => {
  const hash = createHash('sha256');
  if (existsSync(MODELS)) for (const f of readdirSync(MODELS).filter((n) => n.endsWith('.glb')).sort()) hash.update(f).update(readFileSync(`${MODELS}/${f}`));
  return hash.digest('hex').slice(0, 10);
};

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  define: { __MODEL_VERSION__: JSON.stringify(modelVersion()) },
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
