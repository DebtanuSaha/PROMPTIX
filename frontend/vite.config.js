import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    // Required for Docker: without this, Vite only accepts connections
    // from inside the container itself, which Docker's port mapping
    // can't reach. Harmless for plain local `npm run dev` too.
    host: true,
  },
});