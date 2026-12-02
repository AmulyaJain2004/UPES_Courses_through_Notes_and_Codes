import type { RouteObject } from "react-router-dom";

import { RootLayout } from "./layout/RootLayout";
import { AboutPage } from "./pages/AboutPage";
import { ContactPage } from "./pages/ContactPage";
import { CoursePage } from "./pages/CoursePage";
import { FileViewerPage } from "./pages/FileViewerPage";
import { HomePage } from "./pages/HomePage";
import { NotFoundPage } from "./pages/NotFoundPage";
import { ResourcesPage } from "./pages/ResourcesPage";

/**
 * The route table, shared by the browser router (main.tsx) and the build-time
 * pre-renderer (entry-server.tsx). Course pages are looked up by their full
 * path in the content catalog.
 */
export const routes: RouteObject[] = [
  {
    element: <RootLayout />,
    children: [
      { path: "/", element: <HomePage /> },
      { path: "/resources", element: <ResourcesPage /> },
      { path: "/resources/:resourceSlug", element: <CoursePage /> },
      { path: "/training/:trainingSlug", element: <CoursePage /> },
      { path: "/about", element: <AboutPage /> },
      { path: "/contact", element: <ContactPage /> },
      { path: "/view/*", element: <FileViewerPage /> },
      { path: "/:yearSlug", element: <HomePage /> },
      { path: "/:yearSlug/:semesterSlug/:courseSlug", element: <CoursePage /> },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
];
