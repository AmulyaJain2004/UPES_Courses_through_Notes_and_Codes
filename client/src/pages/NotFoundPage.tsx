import { Link } from "react-router-dom";

import { BRAND_BUTTON } from "../components/ui/Buttons";
import { useDocumentHead } from "../seo/documentHead";

export function NotFoundPage() {
  useDocumentHead({ title: "Not found" });
  return (
    <div className="flex flex-col items-start gap-4 py-12">
      <p className="text-xs uppercase tracking-[0.2em] text-ink-muted">Error 404</p>
      <h1 className="text-3xl font-bold">Page not found</h1>
      <p className="text-base text-ink-muted">This page doesn't exist, or the folder was renamed.</p>
      <Link to="/" className={BRAND_BUTTON}>
        Browse all subjects
      </Link>
    </div>
  );
}
