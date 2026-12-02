import { CourseList } from "../components/course/CourseList";
import { Icon } from "../components/ui/Icon";
import { contentCatalog } from "../content/catalog";
import { repositoryUrls } from "../content/repositoryUrls";
import { useDocumentTitle } from "../hooks/useDocumentTitle";

export function ResourcesPage() {
  useDocumentTitle("Resources");
  const syllabusPath = contentCatalog.syllabusPath;

  return (
    <div className="flex flex-col gap-8">
      <header className="flex flex-col gap-2">
        <h1 className="text-3xl font-bold tracking-tight">Resources</h1>
        <p className="max-w-2xl text-ink-muted">
          Material that isn't tied to one subject: the official syllabus, placement prep, GATE, roadmaps and more.
        </p>
      </header>

      {syllabusPath && (
        <a
          href={repositoryUrls.view(syllabusPath)}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center justify-between gap-4 rounded-2xl border border-line bg-surface px-5 py-4 hover:bg-surface-muted"
        >
          <span className="flex flex-col gap-0.5">
            <span className="font-semibold">B.Tech CSE syllabus (PDF)</span>
            <span className="text-sm text-ink-muted">Every semester, lab and specialization, unit by unit</span>
          </span>
          <Icon name="external" className="shrink-0 opacity-60" />
        </a>
      )}

      <section aria-labelledby="categories-title" className="flex flex-col gap-3">
        <h2 id="categories-title" className="px-1 text-lg font-semibold">Categories</h2>
        <CourseList courses={contentCatalog.resources} />
      </section>
    </div>
  );
}
