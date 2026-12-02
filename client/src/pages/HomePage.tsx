import { useDeferredValue } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";

import { CourseList } from "../components/course/CourseList";
import { SearchBox } from "../components/search/SearchBox";
import { SearchResults } from "../components/search/SearchResults";
import { SemesterBadge } from "../components/ui/Badges";
import { ContributeCallout } from "../components/ui/ContributeCallout";
import { Icon } from "../components/ui/Icon";
import { contentCatalog, searchContent } from "../content/catalog";
import type { AcademicYear } from "../content/types";
import { useIsHydrated } from "../hooks/useIsHydrated";
import { useDocumentHead } from "../seo/documentHead";
import { formatFileCount } from "../utils/format";
import { NotFoundPage } from "./NotFoundPage";

const SEARCH_PARAM = "q";

function YearTabs({ selectedYear }: { selectedYear: AcademicYear }) {
  return (
    <nav aria-label="Academic year" className="grid auto-cols-fr grid-flow-col border border-line bg-surface">
      {contentCatalog.years.map((year) => {
        const isSelected = year.slug === selectedYear.slug;
        return (
          <Link
            key={year.slug}
            to={year.route}
            aria-current={isSelected ? "page" : undefined}
            className={`flex min-h-12 items-center justify-center border-b-[3px] text-[15px] ${
              isSelected
                ? "border-accent bg-surface-muted font-bold text-ink"
                : "border-transparent text-ink-muted hover:bg-surface-muted hover:text-ink"
            }`}
          >
            {year.title}
          </Link>
        );
      })}
    </nav>
  );
}

function YearOverview({ year }: { year: AcademicYear }) {
  const subjectsNeedingContent = year.semesters
    .flatMap((semester) => semester.courses)
    .filter((course) => course.needsContent).length;

  return (
    <div className="flex flex-col gap-10">
      {year.semesters.map((semester) => (
        <section key={semester.slug} id={semester.slug} aria-labelledby={`${semester.slug}-title`} className="scroll-mt-24">
          <div className="mb-3 flex items-center justify-between gap-3 border-b border-line pb-2">
            <h2 id={`${semester.slug}-title`} className="flex items-center gap-3 text-xl font-bold">
              <SemesterBadge semesterNumber={semester.number} />
              {semester.isSpecialization ? "Specializations" : "Core subjects"}
            </h2>
            <span className="text-xs text-ink-muted">{semester.courses.length} subjects</span>
          </div>
          <CourseList courses={semester.courses} />
        </section>
      ))}

      {subjectsNeedingContent > 0 && (
        <ContributeCallout
          title={`${subjectsNeedingContent} subjects in ${year.title} still need notes`}
          description="Have notes, lab code or past papers for one of them? Add them and help the next batch."
        />
      )}
    </div>
  );
}

function CollectionLinks() {
  const [training] = contentCatalog.training;
  const linkClass =
    "flex min-h-24 items-center justify-between gap-3 border border-line bg-surface-gradient px-5 py-4 hover:bg-surface-muted";

  return (
    <section aria-label="More collections" className="grid gap-4 sm:grid-cols-2">
      {training && (
        <Link to={training.route} className={linkClass}>
          <span className="flex flex-col gap-1">
            <span className="text-lg font-bold">{training.title}</span>
            <span className="text-xs text-ink-muted">{formatFileCount(training.fileCount)} · notebooks and datasets</span>
          </span>
          <Icon name="chevronRight" className="opacity-60" />
        </Link>
      )}
      <Link to="/resources" className={linkClass}>
        <span className="flex flex-col gap-1">
          <span className="text-lg font-bold">Resources</span>
          <span className="text-xs text-ink-muted">Syllabus, placements, GATE, roadmaps</span>
        </span>
        <Icon name="chevronRight" className="opacity-60" />
      </Link>
    </section>
  );
}

export function HomePage() {
  const { yearSlug } = useParams();
  const [searchParams, setSearchParams] = useSearchParams();
  // Pre-rendered HTML has no query, so the URL's query is applied only after hydration.
  const isHydrated = useIsHydrated();
  const query = isHydrated ? (searchParams.get(SEARCH_PARAM) ?? "") : "";
  const deferredQuery = useDeferredValue(query);

  const selectedYear = yearSlug ? contentCatalog.findYear(yearSlug) : contentCatalog.years[0];
  useDocumentHead({
    title: yearSlug && selectedYear ? selectedYear.title : null,
    description: yearSlug && selectedYear
      ? `Every ${selectedYear.title} UPES B.Tech CSE subject, core and specialization: notes, lab experiments and slides.`
      : undefined,
  });
  if (!selectedYear) return <NotFoundPage />;

  const updateQuery = (nextQuery: string) =>
    setSearchParams(nextQuery ? { [SEARCH_PARAM]: nextQuery } : {}, { replace: true });
  const isSearching = deferredQuery.trim().length > 0;

  return (
    <div className="flex flex-col gap-10">
      <section className="-mx-4 -mt-6 flex flex-col gap-6 bg-hero px-5 py-8 sm:mx-0 sm:mt-0 sm:px-10 sm:py-12">
        <div className="flex flex-col gap-3">
          <p className="text-xs uppercase tracking-[0.2em] opacity-75">UPES B.Tech CSE · Open notes</p>
          <h1 className="text-3xl font-bold leading-tight sm:text-4xl">Every course, in one place.</h1>
          <p className="max-w-2xl text-base leading-relaxed opacity-85">
            Notes, lab code and slides shared by students. Free and open source.
          </p>
          <p className="text-xs uppercase tracking-wider opacity-75">
            {formatFileCount(contentCatalog.totalFileCount())} · {contentCatalog.subjects().length} subjects ·{" "}
            {contentCatalog.years.length} years
          </p>
        </div>
        <SearchBox query={query} onQueryChange={updateQuery} />
      </section>

      {isSearching ? (
        <SearchResults query={deferredQuery} results={searchContent(deferredQuery)} />
      ) : (
        <>
          <YearTabs selectedYear={selectedYear} />
          <YearOverview year={selectedYear} />
          <CollectionLinks />
        </>
      )}
    </div>
  );
}
