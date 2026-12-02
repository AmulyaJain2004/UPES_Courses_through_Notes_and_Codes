import { repositoryUrls } from "../content/repositoryUrls";
import type { RepositoryFile } from "../content/types";

export type PreviewKind = "markdown" | "pdf" | "notebook" | "image" | "code" | "none";

const EXTENSIONS_BY_KIND: Record<Exclude<PreviewKind, "none">, readonly string[]> = {
  markdown: ["md", "markdown"],
  pdf: ["pdf"],
  notebook: ["ipynb"],
  image: ["png", "jpg", "jpeg", "gif", "webp", "svg"],
  code: [
    "py", "java", "c", "cpp", "cc", "h", "hpp", "ino", "cs", "js", "jsx", "ts", "tsx", "sql", "sh", "bash",
    "r", "json", "xml", "html", "css", "yml", "yaml", "txt", "csv", "go", "rs", "kt", "php", "rb",
  ],
};

/** Larger files are offered as downloads instead, so phones don't stall. */
const MAX_PREVIEW_BYTES: Record<Exclude<PreviewKind, "none">, number> = {
  markdown: 2 * 1024 * 1024,
  code: 2 * 1024 * 1024,
  notebook: 10 * 1024 * 1024,
  image: 15 * 1024 * 1024,
  pdf: 60 * 1024 * 1024,
};

export function previewKindOf(file: RepositoryFile): PreviewKind {
  for (const [kind, extensions] of Object.entries(EXTENSIONS_BY_KIND) as [Exclude<PreviewKind, "none">, readonly string[]][]) {
    if (extensions.includes(file.extension)) {
      return file.sizeBytes <= MAX_PREVIEW_BYTES[kind] ? kind : "none";
    }
  }
  return "none";
}

export function canPreview(file: RepositoryFile): boolean {
  return previewKindOf(file) !== "none";
}

/** The site's own viewer page for a repository file. */
export function viewerRoute(path: string): string {
  return `/view/${path.split("/").map(encodeURIComponent).join("/")}`;
}

/** Where file contents are fetched from: GitHub's raw host, which allows cross-origin reads. */
export function rawFileUrl(path: string): string {
  return repositoryUrls.download(path);
}
