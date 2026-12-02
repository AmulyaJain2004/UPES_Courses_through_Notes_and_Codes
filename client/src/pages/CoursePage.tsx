import { Link, useLocation } from "react-router-dom";

import { SectionCard } from "../components/course/SectionCard";
import { ContributeCallout } from "../components/ui/ContributeCallout";
import { Icon } from "../components/ui/Icon";
import { contentCatalog } from "../content/catalog";
import { repositoryUrls } from "../content/repositoryUrls";
import type { Course } from "../content/types";
import { useDocumentHead } from "../seo/documentHead";
import { formatFileCount } from "../utils/format";
import { NotFoundPage } from "./NotFoundPage";

const HERO_LINK =
  "inline-flex min-h-10 items-center gap-1.5 border border-white/30 px-3 text-xs uppercase tracking-wider hover:bg-white/10";

function Breadcrumbs({ course }: { course: Course }) {
  const crumbs = [{ label: "Browse", route: "/" }, ...course.breadcrumbs];
  return (
    <nav aria-label="Breadcrumb">
      <ol className="flex flex-wrap items-center gap-1 text-xs uppercase tracking-wider opacity-80">
        {crumbs.map((crumb, index) => (
          <li key={crumb.route} className="flex items-center gap-1">
            {index > 0 && <Icon name="chevronRight" size={12} className="opacity-60" />}
            <Link to={crumb.route} className="hover:underline">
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
    <nav aria-label="Sections" className="no-scrollbar -mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0">
      <ul className="flex gap-2">
        {titledSections.map((section) => (
          <li key={section.slug}>
            <a
              href={`#${section.slug}`}
              className="inline-flex min-h-10 items-center whitespace-nowrap border border-line-strong bg-surface px-3 hover:bg-surface-muted"
            >
              {section.title}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  );
}

function describeCourse(course: Course): string {
  if (course.fileCount === 0) {
    return `${course.title} at UPES B.Tech CSE: no material yet. Add notes, lab code or past papers on GitHub.`;
  }
  const where = course.semesterTitle ? `, ${course.semesterTitle} of UPES B.Tech CSE` : " at UPES B.Tech CSE";
  return `${formatFileCount(course.fileCount)} of notes, lab code and slides for ${course.title}${where}. Shared by students.`;
}

export function CoursePage() {
  const { pathname } = useLocation();
  const course = contentCatalog.findCourse(pathname);
  useDocumentHead({ title: course?.title ?? "Not found", description: course ? describeCourse(course) : undefined });
  if (!course) return <NotFoundPage />;

  const syllabusPath = course.kind === "subject" ? contentCatalog.syllabusPath : null;

  return (
    <article className="flex flex-col gap-8">
      <header className="-mx-4 -mt-6 flex flex-col gap-4 bg-hero px-5 py-7 sm:mx-0 sm:mt-0 sm:px-8 sm:py-9">
        <Breadcrumbs course={course} />
        <h1 className="text-3xl font-bold leading-tight">{course.title}</h1>
        <div className="flex flex-wrap items-center gap-2">
          {course.semesterNumber !== null && (
            <span className="text-xs uppercase tracking-wider opacity-80">{course.semesterTitle}</span>
          )}
          <span className="text-xs uppercase tracking-wider opacity-80">
            {course.semesterNumber !== null && "· "}
            {formatFileCount(course.fileCount)}
          </span>
        </div>
        <div className="flex flex-wrap gap-2">
          {syllabusPath && (
            <a href={repositoryUrls.view(syllabusPath)} target="_blank" rel="noopener noreferrer" className={HERO_LINK}>
              Syllabus PDF
            </a>
          )}
          <a href={repositoryUrls.folder(course.folderPath)} target="_blank" rel="noopener noreferrer" className={HERO_LINK}>
            Folder on GitHub
            <Icon name="external" size={12} />
          </a>
        </div>
      </header>

      <SectionJumpLinks course={course} />

      {course.sections.length === 0 ? (
        <ContributeCallout
          title="No material here yet"
          description="Be the first to add notes, lab code or past papers for this subject. It takes a few minutes on GitHub."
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

