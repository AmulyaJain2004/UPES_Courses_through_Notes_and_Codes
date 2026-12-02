import { Link } from "react-router-dom";

import { ISSUES_URL, REPOSITORY_URL } from "../config/repository";

export function SiteFooter() {
  return (
    <footer className="mt-16 border-t border-line">
      <div className="mx-auto flex max-w-5xl flex-col gap-4 px-4 py-8 text-sm text-ink-muted sm:flex-row sm:items-start sm:justify-between sm:px-6">
        <div className="flex max-w-md flex-col gap-1.5">
          <p className="font-semibold text-ink">UPES Notes</p>
          <p>
            A student-run, open-source project. Not affiliated with or endorsed by UPES. Code is MIT licensed; original
            notes are CC BY-SA 4.0.
          </p>
        </div>
        <nav aria-label="Footer" className="flex flex-wrap gap-x-5 gap-y-2">
          <Link to="/about" className="hover:text-ink">About</Link>
          <Link to="/contact" className="hover:text-ink">Contact</Link>
          <a href={REPOSITORY_URL} target="_blank" rel="noopener noreferrer" className="hover:text-ink">GitHub</a>
          <a href={ISSUES_URL} target="_blank" rel="noopener noreferrer" className="hover:text-ink">Report an issue</a>
        </nav>
      </div>
    </footer>
  );
}
