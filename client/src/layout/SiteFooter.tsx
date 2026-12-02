import { Link } from "react-router-dom";

import { ISSUES_URL, REPOSITORY_URL } from "../config/repository";
import { SITE_FULL_NAME } from "../config/site";

export function SiteFooter() {
  return (
    <footer className="mt-16 bg-hero">
      <div className="mx-auto flex max-w-5xl flex-col gap-5 px-4 py-10 sm:flex-row sm:items-start sm:justify-between sm:px-6">
        <div className="flex max-w-md flex-col gap-2">
          <p className="text-lg font-bold">{SITE_FULL_NAME}</p>
          <p className="leading-relaxed opacity-80">
            A student-run, open-source project. Not affiliated with or endorsed by UPES. Code is MIT licensed and original
            notes are CC BY-SA 4.0.
          </p>
        </div>
        <nav aria-label="Footer" className="flex flex-wrap gap-x-6 gap-y-2 font-mono text-xs uppercase tracking-wider">
          <Link to="/about" className="opacity-80 hover:opacity-100">About</Link>
          <Link to="/contact" className="opacity-80 hover:opacity-100">Contact</Link>
          <a href={REPOSITORY_URL} target="_blank" rel="noopener noreferrer" className="opacity-80 hover:opacity-100">GitHub</a>
          <a href={ISSUES_URL} target="_blank" rel="noopener noreferrer" className="opacity-80 hover:opacity-100">Report an issue</a>
        </nav>
      </div>
    </footer>
  );
}
