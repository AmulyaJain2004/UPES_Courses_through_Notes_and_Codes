import { Link, useLocation } from "react-router-dom";

import { SectionCard } from "../components/course/SectionCard";
import { SemesterBadge } from "../components/ui/Badges";
import { ContributeCallout } from "../components/ui/ContributeCallout";
import { Icon } from "../components/ui/Icon";
import { contentCatalog } from "../content/catalog";
import { repositoryUrls } from "../content/repositoryUrls";
import type { Course } from "../content/types";
import { useDocumentTitle } from "../hooks/useDocumentTitle";
import { formatFileCount } from "../utils/format";
import { NotFoundPage } from "./NotFoundPage";

const CHIP_LINK =
  "inline-flex min-h-9 items-center gap-1.5 rounded-full border border-line bg-surface px-3 text-sm font-medium hover:bg-surface-muted";

function Breadcrumbs({ course }: { course: Course }) {
  const crumbs = [{ label: "Browse", route: "/" }, ...course.breadcrumbs];
  return (
    <nav aria-label="Breadcrumb">
      <ol className="flex flex-wrap items-center gap-1 text-sm text-ink-muted">
        {crumbs.map((crumb, index) => (
          <li key={crumb.route} className="flex items-center gap-1">
            {index > 0 && <Icon name="chevronRight" size={14} className="opacity-50" />}
            <Link to={crumb.route} className="rounded hover:text-ink">
              {crumb.label}
            </Link>
          </li>
        ))}
      </ol>
    </nav>
  );
}

function SectionJumpLinks({ course }: { course: Course }) {
  const titledSections = course.sections.filter((section) => section.title !== null);
  if (titledSections.length < 3) return null;

  return (
    <nav aria-label="Sections" className="-mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0">
      <ul className="flex gap-2">
        {titledSections.map((section) => (
          <li key={section.slug}>
            <a href={`#${section.slug}`} className={`${CHIP_LINK} whitespace-nowrap`}>
              {section.title}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  );
}

export function CoursePage() {
  const { pathname } = useLocation();
  const course = contentCatalog.findCourse(pathname);
  useDocumentTitle(course?.title ?? "Not found");
  if (!course) return <NotFoundPage />;

  const syllabusPath = course.kind === "subject" ? contentCatalog.syllabusPath : null;

  return (
    <article className="flex flex-col gap-6">
      <header className="flex flex-col gap-4">
        <Breadcrumbs course={course} />
        <h1 className="text-3xl font-bold tracking-tight">{course.title}</h1>
        <div className="flex flex-wrap items-center gap-2">
          {course.semesterNumber !== null && (
            <SemesterBadge semesterNumber={course.semesterNumber} label={course.semesterTitle ?? undefined} />
          )}
          <span className="px-1 text-sm text-ink-muted">{formatFileCount(course.fileCount)}</span>
          {syllabusPath && (
            <a href={repositoryUrls.view(syllabusPath)} target="_blank" rel="noopener noreferrer" className={CHIP_LINK}>
              Syllabus (PDF)
            </a>
          )}
          <a href={repositoryUrls.folder(course.folderPath)} target="_blank" rel="noopener noreferrer" className={CHIP_LINK}>
            Open folder on GitHub
            <Icon name="external" size={14} />
          </a>
        </div>
        <SectionJumpLinks course={course} />
      </header>

      {course.sections.length === 0 ? (
        <ContributeCallout
          title="No material here yet"
          description="Be the first to add notes, lab code or past papers for this subject — it takes a few minutes on GitHub."
        />
      ) : (
        <>
          {course.sections.map((section) => (
            <SectionCard key={section.slug} section={section} />
          ))}
          <ContributeCallout
            title="Have something to add?"
            description="Past papers, better notes or missing experiments help everyone in the next batch."
          />
        </>
      )}
    </article>
  );
}
