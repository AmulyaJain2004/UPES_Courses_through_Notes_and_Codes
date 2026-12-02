import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: {
    outDir: "dist",
    sourcemap: false,
    rollupOptions: {
      output: {
        // Libraries change rarely and content on every push: separate chunks
        // let browsers keep the cached framework when only content changes.
        manualChunks(moduleId) {
          if (moduleId.includes("node_modules")) return "framework";
          if (moduleId.includes("content-index.json")) return "content";
          return undefined;
        },
      },
    },
  },
  test: {
    environment: "node",
    include: ["src/**/*.test.ts", "scripts/**/*.test.ts"],
  },
});
