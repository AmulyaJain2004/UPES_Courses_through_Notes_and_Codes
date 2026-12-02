import { useLocation } from "react-router-dom";

import { Breadcrumbs } from "../components/course/Breadcrumbs";
import { SectionCard } from "../components/course/SectionCard";
import { StudyKitSection } from "../components/course/StudyKitSection";
import { HERO_LINK } from "../components/ui/Buttons";
import { ContributeCallout } from "../components/ui/ContributeCallout";
import { Icon } from "../components/ui/Icon";
import { contentCatalog } from "../content/catalog";
import { repositoryUrls } from "../content/repositoryUrls";
import type { Course } from "../content/types";
import { useDocumentHead } from "../seo/documentHead";
import { formatFileCount } from "../utils/format";
import { NotFoundPage } from "./NotFoundPage";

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

/** Files shared by students over the years: everything outside the study kit. */
function ArchiveSection({ course, isSubject }: { course: Course; isSubject: boolean }) {
  return (
    <section aria-labelledby="archive-title" className="flex flex-col gap-6">
      {isSubject && (
        <div className="flex items-baseline justify-between border-b border-line pb-2">
          <h2 id="archive-title" className="text-xl font-bold">Archive</h2>
          <span className="text-xs text-ink-muted">Lab code, slides and notes shared by students</span>
        </div>
      )}
      <SectionJumpLinks course={course} />
      {course.sections.length === 0 ? (
        <ContributeCallout
          title="Nothing in the archive yet"
          description="Have lab code, class notes or past papers for this subject? Add them on GitHub in a few minutes."
        />
      ) : (
        course.sections.map((section) => <SectionCard key={section.slug} section={section} />)
      )}
    </section>
  );
}

function describeCourse(course: Course): string {
  if (course.fileCount === 0 && !course.studyKit.notes) {
    return `${course.title} at UPES B.Tech CSE: a free AI study prompt, and space for notes, lab code and past papers.`;
  }
  const where = course.semesterTitle ? `, ${course.semesterTitle} of UPES B.Tech CSE` : " at UPES B.Tech CSE";
  return `Study notes, a free AI study prompt, and ${formatFileCount(course.fileCount)} of lab code and slides for ${course.title}${where}.`;
}

export function CoursePage() {
  const { pathname } = useLocation();
  const course = contentCatalog.findCourse(pathname);
  useDocumentHead({ title: course?.title ?? "Not found", description: course ? describeCourse(course) : undefined });
  if (!course) return <NotFoundPage />;

  const isSubject = course.kind === "subject";
  const syllabusPath = isSubject ? contentCatalog.syllabusPath : null;

  return (
    <article className="flex flex-col gap-10">
      <header className="-mx-4 -mt-6 flex flex-col gap-4 bg-hero px-5 py-7 sm:mx-0 sm:mt-0 sm:px-8 sm:py-9">
        <Breadcrumbs crumbs={course.breadcrumbs} />
        <h1 className="text-3xl font-bold leading-tight">{course.title}</h1>
        <p className="text-xs uppercase tracking-wider opacity-80">
          {course.semesterTitle && `${course.semesterTitle} · `}
          {formatFileCount(course.fileCount)}
        </p>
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

      {isSubject && <StudyKitSection course={course} />}
      <ArchiveSection course={course} isSubject={isSubject} />

      {course.sections.length > 0 && (
        <ContributeCallout
          title="Have something to add?"
          description="Past papers, better notes or missing experiments help everyone in the next batch."
        />
      )}
    </article>
  );
}
