import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/test-setup.js',
    // Tests live next to the code they cover (src/__tests__). The runnable
    // entry point is the ofbiz-frontend test skill under skills/testing/.
    include: ['src/__tests__/**/*.test.{js,jsx}'],
    css: false,
    restoreMocks: true,
    clearMocks: true,
    unstubGlobals: true,
    testTimeout: 10000,
  },
})
