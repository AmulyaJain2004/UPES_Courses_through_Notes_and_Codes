import { Link } from "react-router-dom";

import { useDocumentTitle } from "../hooks/useDocumentTitle";

export function NotFoundPage() {
  useDocumentTitle("Not found");
  return (
    <div className="flex flex-col items-start gap-4 py-12">
      <h1 className="text-3xl font-bold tracking-tight">Page not found</h1>
      <p className="text-ink-muted">This page doesn't exist, or the folder was renamed.</p>
      <Link to="/" className="inline-flex min-h-11 items-center rounded-xl bg-accent px-4 font-semibold text-on-accent hover:opacity-90">
        Browse all subjects
      </Link>
    </div>
  );
}
