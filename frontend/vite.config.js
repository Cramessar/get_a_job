import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

// While developing, the website runs on its own port and passes /api calls to the server.
export default defineConfig({
  plugins: [react()],
  server: { host: '127.0.0.1', proxy: { '/api': 'http://127.0.0.1:8765' } },
});
