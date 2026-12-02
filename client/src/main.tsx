import { StrictMode } from "react";
import { createRoot, hydrateRoot } from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router-dom";

import "./index.css";
import { routes } from "./routes";

const rootElement = document.getElementById("root");
if (!rootElement) throw new Error("Missing #root element in index.html");

const router = createBrowserRouter(routes);
const application = (
  <StrictMode>
    <RouterProvider router={router} />
  </StrictMode>
);

// Production pages arrive pre-rendered: attach to that HTML instead of
// re-creating it. The dev server serves an empty #root, so render normally.
if (rootElement.hasChildNodes()) {
  hydrateRoot(rootElement, application);
} else {
  createRoot(rootElement).render(application);
}
