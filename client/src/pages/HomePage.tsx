import { useDeferredValue } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";

import { CourseList } from "../components/course/CourseList";
import { SearchBox } from "../components/search/SearchBox";
import { SearchResults } from "../components/search/SearchResults";
import { SemesterBadge } from "../components/ui/Badges";
import { ContributeCallout } from "../components/ui/ContributeCallout";
import { Icon } from "../components/ui/Icon";
import { contentCatalog, contentSearch } from "../content/catalog";
import type { AcademicYear } from "../content/types";
import { useDocumentTitle } from "../hooks/useDocumentTitle";
import { formatFileCount } from "../utils/format";
import { NotFoundPage } from "./NotFoundPage";

const SEARCH_PARAM = "q";

function YearTabs({ selectedYear }: { selectedYear: AcademicYear }) {
  return (
    <nav aria-label="Academic year" className="flex gap-1 rounded-xl bg-surface-muted p-1">
      {contentCatalog.years.map((year) => {
        const isSelected = year.slug === selectedYear.slug;
        return (
          <Link
            key={year.slug}
            to={year.route}
            aria-current={isSelected ? "page" : undefined}
            className={`flex min-h-10 flex-1 items-center justify-center rounded-lg text-sm ${
              isSelected ? "bg-surface font-semibold text-ink shadow-sm" : "font-medium text-ink-muted hover:text-ink"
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
    <div className="flex flex-col gap-8">
      {year.semesters.map((semester) => (
        <section key={semester.slug} id={semester.slug} aria-labelledby={`${semester.slug}-title`} className="scroll-mt-24">
          <div className="mb-3 flex items-center justify-between gap-3 px-1">
            <h2 id={`${semester.slug}-title`} className="flex items-center gap-2.5 text-lg font-semibold">
              <SemesterBadge semesterNumber={semester.number} />
              {semester.isSpecialization ? "Specializations" : "Core subjects"}
            </h2>
            <span className="text-sm text-ink-muted">{semester.courses.length} subjects</span>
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
    "flex min-h-20 items-center justify-between gap-3 rounded-2xl border border-line bg-surface px-5 py-4 hover:bg-surface-muted";

  return (
    <section aria-label="More collections" className="grid gap-3 sm:grid-cols-2">
      {training && (
        <Link to={training.route} className={linkClass}>
          <span className="flex flex-col gap-0.5">
            <span className="font-semibold">{training.title}</span>
            <span className="text-sm text-ink-muted">{formatFileCount(training.fileCount)} · notebooks and datasets</span>
          </span>
          <Icon name="chevronRight" className="opacity-60" />
        </Link>
      )}
      <Link to="/resources" className={linkClass}>
        <span className="flex flex-col gap-0.5">
          <span className="font-semibold">Resources</span>
          <span className="text-sm text-ink-muted">Syllabus, placements, GATE, roadmaps</span>
        </span>
        <Icon name="chevronRight" className="opacity-60" />
      </Link>
    </section>
  );
}

export function HomePage() {
  const { yearSlug } = useParams();
  const [searchParams, setSearchParams] = useSearchParams();
  const query = searchParams.get(SEARCH_PARAM) ?? "";
  const deferredQuery = useDeferredValue(query);

  const selectedYear = yearSlug ? contentCatalog.findYear(yearSlug) : contentCatalog.years[0];
  useDocumentTitle(yearSlug && selectedYear ? selectedYear.title : null);
  if (!selectedYear) return <NotFoundPage />;

  const updateQuery = (nextQuery: string) =>
    setSearchParams(nextQuery ? { [SEARCH_PARAM]: nextQuery } : {}, { replace: true });
  const isSearching = deferredQuery.trim().length > 0;

  return (
    <div className="flex flex-col gap-8">
      <section className="flex flex-col gap-5">
        <div className="flex flex-col gap-2">
          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">Every UPES CSE course, in one place.</h1>
          <p className="max-w-2xl text-ink-muted sm:text-lg">
            Notes, lab code and slides shared by students — {formatFileCount(contentCatalog.totalFileCount())} across{" "}
            {contentCatalog.subjects().length} subjects. Free and open source.
          </p>
        </div>
        <SearchBox query={query} onQueryChange={updateQuery} />
      </section>

      {isSearching ? (
        <SearchResults query={deferredQuery} results={contentSearch.search(deferredQuery)} />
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
