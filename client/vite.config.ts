import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

const FRAMEWORK_PACKAGES = /[\\/]node_modules[\\/](react|react-dom|react-router|react-router-dom|scheduler|cookie|set-cookie-parser)[\\/]/;

export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: {
    outDir: "dist",
    sourcemap: false,
    rollupOptions: {
      output: {
        // The framework changes rarely and content on every push: separate chunks
        // let browsers keep the cached framework when only content changes.
        // Viewer libraries (pdf.js, Markdown, highlight.js) are left out on
        // purpose so they stay in lazy chunks loaded only when a file is opened.
        manualChunks(moduleId) {
          if (FRAMEWORK_PACKAGES.test(moduleId)) return "framework";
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
