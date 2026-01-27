import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { resolve } from "path";

const APP_NAME = "livecoding-agent";
const APP_UI_PATH = "./src/livecoding_agent_app/ui";

export default defineConfig({
  root: APP_UI_PATH,
  publicDir: "./public",
  plugins: [
    react(),
    tailwindcss(),
  ],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
  resolve: {
    alias: {
      "@": resolve(process.cwd(), APP_UI_PATH),
    },
  },
  build: {
    outDir: "../__dist__",
    emptyOutDir: true,
  },
  define: {
    __APP_NAME__: JSON.stringify(APP_NAME),
  },
});
