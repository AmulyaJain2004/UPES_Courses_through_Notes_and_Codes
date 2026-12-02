import { Link } from "react-router-dom";

import type { SearchResult } from "../../content/ContentSearch";
import { repositoryUrls } from "../../content/repositoryUrls";
import { FileTypeBadge, SemesterBadge } from "../ui/Badges";
import { Icon } from "../ui/Icon";

const ROW = "flex min-h-14 items-center gap-3 px-4 py-2.5 hover:bg-surface-muted";

function ResultRow({ result }: { result: SearchResult }) {
  if (result.kind === "course") {
    const { course } = result;
    return (
      <Link to={course.route} className={ROW}>
        <span className="flex min-w-0 flex-1 flex-col">
          <span className="font-semibold">{course.title}</span>
          <span className="font-mono text-xs text-ink-muted">
            {course.breadcrumbs.map((crumb) => crumb.label).join(" / ") || "Collection"}
          </span>
        </span>
        {course.semesterNumber !== null && <SemesterBadge semesterNumber={course.semesterNumber} />}
        <Icon name="chevronRight" size={16} className="opacity-60" />
      </Link>
    );
  }

  const { file, course } = result;
  return (
    <a href={repositoryUrls.view(file.path)} target="_blank" rel="noopener noreferrer" className={ROW}>
      <FileTypeBadge extension={file.extension} />
      <span className="flex min-w-0 flex-1 flex-col">
        <span className="break-words font-semibold">{file.displayName}</span>
        <span className="font-mono text-xs text-ink-muted">{course.title}</span>
      </span>
      <Icon name="external" size={16} className="opacity-60" />
    </a>
  );
}

export function SearchResults({ query, results }: { query: string; results: SearchResult[] }) {
  if (results.length === 0) {
    return (
      <p className="border border-line bg-surface px-4 py-8 text-center text-ink-muted">
        Nothing matches “{query}”. Try a subject name like “DBMS” or a file name.
      </p>
    );
  }

  return (
    <section aria-label="Search results" className="flex flex-col gap-2">
      <p className="font-mono text-xs uppercase tracking-wider text-ink-muted" aria-live="polite">
        {results.length === 1 ? "1 result" : `${results.length} results`}
      </p>
      <ul className="divide-y divide-line border border-line bg-surface-gradient">
        {results.map((result) => (
          <li key={result.key}>
            <ResultRow result={result} />
          </li>
        ))}
      </ul>
    </section>
  );
}
