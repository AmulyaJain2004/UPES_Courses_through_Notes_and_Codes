import { CourseList } from "../components/course/CourseList";
import { Icon } from "../components/ui/Icon";
import { contentCatalog } from "../content/catalog";
import { repositoryUrls } from "../content/repositoryUrls";
import { useDocumentTitle } from "../hooks/useDocumentTitle";

export function ResourcesPage() {
  useDocumentTitle("Resources");
  const syllabusPath = contentCatalog.syllabusPath;

  return (
    <div className="flex flex-col gap-10">
      <header className="-mx-4 -mt-6 flex flex-col gap-3 bg-hero px-5 py-8 sm:mx-0 sm:mt-0 sm:px-10 sm:py-10">
        <p className="font-mono text-xs uppercase tracking-[0.2em] opacity-75">Beyond the syllabus</p>
        <h1 className="text-4xl font-bold">Resources</h1>
        <p className="max-w-2xl text-lg leading-relaxed opacity-85">
          Material that isn't tied to one subject: the official syllabus, placement prep, GATE, roadmaps and more.
        </p>
      </header>

      {syllabusPath && (
        <a
          href={repositoryUrls.view(syllabusPath)}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center justify-between gap-4 border border-line border-t-[3px] border-t-accent bg-surface-gradient px-5 py-5 hover:bg-surface-muted"
        >
          <span className="flex flex-col gap-1">
            <span className="text-xl font-bold">B.Tech CSE syllabus</span>
            <span className="font-mono text-xs text-ink-muted">PDF · every semester, lab and specialization</span>
          </span>
          <Icon name="external" className="shrink-0 opacity-60" />
        </a>
      )}

      <section aria-labelledby="categories-title" className="flex flex-col gap-3">
        <h2 id="categories-title" className="border-b border-line pb-2 text-2xl font-bold">Categories</h2>
        <CourseList courses={contentCatalog.resources} />
      </section>
    </div>
  );
}
