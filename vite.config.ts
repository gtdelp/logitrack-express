import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

// https://vitejs.dev/config/
export default defineConfig({
  // Sin @vitejs/plugin-legacy: las tablets del almacén usan navegadores modernos,
  // y así no se genera un segundo bundle ES5 duplicado.
  plugins: [react()],
  build: {
    // @ionic/react registra toda la librería de Web Components (≈1,2 MB, 263 kB gzip).
    // Es una dependencia de terceros cacheada aparte; el código propio ocupa 7,6 kB.
    chunkSizeWarningLimit: 1300,
    rolldownOptions: {
      output: {
        // Separa las librerías de terceros del código propio: se cachean aparte
        // y un cambio en la app no invalida los ~1 MB de Ionic.
        codeSplitting: {
          groups: [
            { name: 'vendor-ionic', test: /node_modules[\/](@ionic|@stencil|ionicons)[\/]/ },
            { name: 'vendor-react', test: /node_modules[\/](react|react-dom|react-router|react-router-dom|scheduler)[\/]/ },
          ],
        },
      },
    },
  },
  test: {
    environment: 'jsdom',
    setupFiles: './src/setupTests.ts',
    // Playwright e2e specs live in e2e/.
    include: ['src/**/*.test.{ts,tsx}'],
  },
});
