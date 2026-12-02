/**
 * Pre-renders every page into dist/ after `vite build`:
 *   dist/index.html, dist/about.html, dist/2nd-year/semester-4/<subject>.html, …
 *   dist/404.html, dist/view.html (file viewer shell), dist/sitemap.xml, dist/robots.txt
 *
 * Each file is complete HTML with its own <title>, description and canonical
 * link, so the site is fully readable and navigable without JavaScript. When
 * JavaScript is available, main.tsx hydrates the same markup.
 * Vercel serves these with `cleanUrls` (see vercel.json).
 */
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

import { SITE_URL } from "../src/config/site.ts";
import type { RenderedPage } from "../src/entry-server.tsx";

const CLIENT_DIRECTORY = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const DIST_DIRECTORY = resolve(CLIENT_DIRECTORY, "dist");
const SERVER_ENTRY_PATH = resolve(CLIENT_DIRECTORY, "dist-server/entry-server.js");

const ROOT_PLACEHOLDER = '<div id="root"></div>';

interface ServerEntry {
  NOT_FOUND_PATH: string;
  VIEWER_SHELL_PATH: string;
  listPagePaths(): string[];
  renderPage(path: string): Promise<RenderedPage>;
}

function escapeHtml(text: string): string {
  return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

/** "/" → index.html, "/about" → about.html, "/2nd-year/x/y" → 2nd-year/x/y.html */
function outputFileFor(path: string): string {
  return path === "/" ? "index.html" : `${path.slice(1)}.html`;
}

class HtmlTemplate {
  constructor(private readonly template: string) {
    if (!template.includes(ROOT_PLACEHOLDER)) throw new Error(`index.html must contain ${ROOT_PLACEHOLDER}`);
  }

  render(page: RenderedPage, canonicalUrl: string | null): string {
    const title = escapeHtml(page.head.title);
    const description = escapeHtml(page.head.description);
    const extraHeadTags = [
      `<meta property="og:title" content="${title}" />`,
      `<meta property="og:description" content="${description}" />`,
      `<meta property="og:type" content="website" />`,
      ...(canonicalUrl
        ? [`<link rel="canonical" href="${canonicalUrl}" />`, `<meta property="og:url" content="${canonicalUrl}" />`]
        : [`<meta name="robots" content="noindex" />`]),
    ].join("\n    ");

    return this.template
      .replace(/<title>[\s\S]*?<\/title>/, `<title>${title}</title>`)
      .replace(/<meta\s+name="description"\s+content="[^"]*"\s*\/>/, `<meta name="description" content="${description}" />`)
      .replace("</head>", `    ${extraHeadTags}\n  </head>`)
      .replace(ROOT_PLACEHOLDER, `<div id="root">${page.html}</div>`);
  }
}

function writeOutput(relativePath: string, contents: string): void {
  const outputPath = resolve(DIST_DIRECTORY, relativePath);
  mkdirSync(dirname(outputPath), { recursive: true });
  writeFileSync(outputPath, contents);
}

function buildSitemap(pagePaths: string[]): string {
  const urls = pagePaths.map((path) => `  <url><loc>${SITE_URL}${path === "/" ? "/" : path}</loc></url>`);
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join("\n")}\n</urlset>\n`;
}

async function prerender(): Promise<void> {
  const serverEntry = (await import(pathToFileURL(SERVER_ENTRY_PATH).href)) as ServerEntry;
  const template = new HtmlTemplate(readFileSync(resolve(DIST_DIRECTORY, "index.html"), "utf8"));
  const pagePaths = serverEntry.listPagePaths();

  for (const path of pagePaths) {
    const page = await serverEntry.renderPage(path);
    const canonicalUrl = `${SITE_URL}${path === "/" ? "/" : path}`;
    writeOutput(outputFileFor(path), template.render(page, canonicalUrl));
  }

  const notFoundPage = await serverEntry.renderPage(serverEntry.NOT_FOUND_PATH);
  writeOutput("404.html", template.render(notFoundPage, null));
  const viewerShellPage = await serverEntry.renderPage(serverEntry.VIEWER_SHELL_PATH);
  writeOutput(outputFileFor(serverEntry.VIEWER_SHELL_PATH), template.render(viewerShellPage, null));
  writeOutput("sitemap.xml", buildSitemap(pagePaths));
  writeOutput("robots.txt", `User-agent: *\nAllow: /\n\nSitemap: ${SITE_URL}/sitemap.xml\n`);

  console.log(`Pre-rendered ${pagePaths.length} pages, 404.html, view.html, sitemap.xml and robots.txt`);
}

prerender().catch((error: unknown) => {
  console.error(error);
  process.exitCode = 1;
});
