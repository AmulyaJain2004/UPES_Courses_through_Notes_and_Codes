import { lazy, Suspense, type ComponentType } from "react";
import { Link, useParams } from "react-router-dom";

import { Breadcrumbs } from "../components/course/Breadcrumbs";
import { HERO_LINK } from "../components/ui/Buttons";
import { Icon } from "../components/ui/Icon";
import { contentCatalog } from "../content/catalog";
import { repositoryUrls } from "../content/repositoryUrls";
import type { RepositoryFile } from "../content/types";
import { useIsHydrated } from "../hooks/useIsHydrated";
import { useDocumentHead } from "../seo/documentHead";
import { formatFileSize } from "../utils/format";
import { previewKindOf, type PreviewKind } from "../viewer/previewKinds";
import { PreviewLoading } from "../viewer/PreviewStatus";
import { NotFoundPage } from "./NotFoundPage";

type PreviewComponent = ComponentType<{ file: RepositoryFile }>;

/** Each renderer (and its library: pdf.js, Markdown, highlight.js) loads only when a file of its kind is opened. */
const PREVIEW_COMPONENTS: Record<Exclude<PreviewKind, "none">, PreviewComponent> = {
  markdown: lazy(() => import("../viewer/renderers/MarkdownPreview")),
  pdf: lazy(() => import("../viewer/renderers/PdfPreview")),
  notebook: lazy(() => import("../viewer/renderers/NotebookPreview")),
  code: lazy(() => import("../viewer/renderers/CodePreview")),
  image: lazy(() => import("../viewer/renderers/ImagePreview")),
};

const HERO_PANEL = "-mx-4 -mt-6 flex flex-col gap-4 bg-hero px-5 py-7 sm:mx-0 sm:mt-0 sm:px-8 sm:py-9";

/**
 * Pre-rendered for /view and served (by a Vercel rewrite) for every /view/...
 * URL; the real file is shown once JavaScript has loaded. The same markup is
 * rendered during hydration, so server and browser agree.
 */
function ViewerShell() {
  return (
    <article className="flex flex-col gap-8">
      <header className={HERO_PANEL}>
        <p className="text-xs uppercase tracking-[0.2em] opacity-75">File viewer</p>
        <h1 className="text-3xl font-bold leading-tight">Opening file…</h1>
      </header>
      <noscript>
        <p className="border border-accent bg-accent-soft px-4 py-3">
          The file viewer needs JavaScript. Every file is also available from its subject page and on GitHub.
        </p>
      </noscript>
      <div className="border border-line bg-surface">
        <PreviewLoading label="Loading…" />
      </div>
    </article>
  );
}

function FileViewer({ file, courseRoute, courseTitle, crumbs }: {
  file: RepositoryFile;
  courseRoute: string;
  courseTitle: string;
  crumbs: { label: string; route: string }[];
}) {
  const previewKind = previewKindOf(file);
  const Preview = previewKind === "none" ? null : PREVIEW_COMPONENTS[previewKind];

  return (
    <article className="flex flex-col gap-8">
      <header className={HERO_PANEL}>
        <Breadcrumbs crumbs={[...crumbs, { label: courseTitle, route: courseRoute }]} />
        <h1 className="break-words text-2xl font-bold leading-tight sm:text-3xl">{file.displayName}</h1>
        <p className="text-xs uppercase tracking-wider opacity-80">
          {file.extension || "file"} · {formatFileSize(file.sizeBytes)}
        </p>
        <div className="flex flex-wrap gap-2">
          <Link to={courseRoute} className={HERO_LINK}>
            <Icon name="arrowLeft" size={12} />
            Back to subject
          </Link>
          <a href={repositoryUrls.download(file.path)} target="_blank" rel="noopener noreferrer" className={HERO_LINK}>
            <Icon name="download" size={12} />
            Download
          </a>
          <a href={repositoryUrls.view(file.path)} target="_blank" rel="noopener noreferrer" className={HERO_LINK}>
            On GitHub
            <Icon name="external" size={12} />
          </a>
        </div>
      </header>

      <div className="border border-line bg-surface">
        {Preview ? (
          <Suspense fallback={<PreviewLoading />}>
            <Preview file={file} />
          </Suspense>
        ) : (
          <p className="px-5 py-10 text-center text-ink-muted">
            This file type can't be previewed here. Use Download or open it on GitHub.
          </p>
        )}
      </div>
    </article>
  );
}

export function FileViewerPage() {
  const isHydrated = useIsHydrated();
  const filePath = useParams()["*"] ?? "";
  const location = isHydrated && filePath ? contentCatalog.findFile(filePath) : undefined;
  useDocumentHead({ title: location ? location.file.name : "File viewer" });

  if (!isHydrated || !filePath) return <ViewerShell />;
  if (!location) return <NotFoundPage />;

  const { file, course } = location;
  return <FileViewer file={file} courseRoute={course.route} courseTitle={course.title} crumbs={course.breadcrumbs} />;
}
