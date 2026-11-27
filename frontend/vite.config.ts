import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Frontend variables (VITE_*) are read from the project-root .env, next to the backend ones.
// API_PROXY lets a second dev server talk to another backend (e.g. a test instance): API_PROXY=http://127.0.0.1:8001
export default defineConfig({
  plugins: [react()],
  envDir: "..",
  server: { port: 5173, proxy: { "/api": process.env.API_PROXY ?? "http://127.0.0.1:8000" } },
});
