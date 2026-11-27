import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Frontend variables (VITE_*) are read from the project-root .env, next to the backend ones.
export default defineConfig({
  plugins: [react()],
  envDir: "..",
  server: { port: 5173, proxy: { "/api": "http://localhost:8000" } },
});
