/**
 * Server entry used only at build time by scripts/prerender.ts: renders any
 * page of the site to static HTML, so every page works (and is indexable)
 * before, or entirely without, JavaScript.
 */
import { StrictMode } from "react";
import { renderToString } from "react-dom/server";
import { createStaticHandler, createStaticRouter, StaticRouterProvider } from "react-router-dom";

import { contentCatalog } from "./content/catalog";
import { routes } from "./routes";
import { DocumentHeadCollector, DocumentHeadContext, type DocumentHead } from "./seo/documentHead";

/** Rendered once and served by the host for any unknown URL. */
export const NOT_FOUND_PATH = "/404";

/** Pre-rendered once; the host serves it for every /view/<file> URL. */
export const VIEWER_SHELL_PATH = "/view";

export interface RenderedPage {
  html: string;
  head: DocumentHead;
}

/** Every URL that gets its own pre-rendered HTML file. */
export function listPagePaths(): string[] {
  return [
    "/",
    "/resources",
    "/about",
    "/contact",
    ...contentCatalog.years.map((year) => year.route),
    ...contentCatalog.allCourses().map((course) => course.route),
  ];
}

const staticHandler = createStaticHandler(routes);

export async function renderPage(path: string): Promise<RenderedPage> {
  const context = await staticHandler.query(new Request(`http://localhost${path}`));
  if (context instanceof Response) {
    throw new Error(`Route ${path} returned a redirect or response; pre-rendering expects plain pages`);
  }

  const router = createStaticRouter(staticHandler.dataRoutes, context);
  const headCollector = new DocumentHeadCollector();
  const html = renderToString(
    <StrictMode>
      <DocumentHeadContext.Provider value={headCollector}>
        <StaticRouterProvider router={router} context={context} hydrate={false} />
      </DocumentHeadContext.Provider>
    </StrictMode>,
  );
  return { html, head: headCollector.head };
}
