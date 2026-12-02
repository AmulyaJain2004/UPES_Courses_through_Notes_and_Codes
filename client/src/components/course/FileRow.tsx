import { repositoryUrls } from "../../content/repositoryUrls";
import type { RepositoryFile } from "../../content/types";
import { formatFileSize } from "../../utils/format";
import { FileTypeBadge } from "../ui/Badges";
import { Icon } from "../ui/Icon";

/** One file: the row opens it on GitHub (which previews PDFs, notebooks and code); the icon fetches the raw file. */
export function FileRow({ file }: { file: RepositoryFile }) {
  return (
    <li className="flex items-center gap-1 pr-2 hover:bg-surface-muted">
      <a
        href={repositoryUrls.view(file.path)}
        target="_blank"
        rel="noopener noreferrer"
        className="flex min-h-12 min-w-0 flex-1 items-center gap-3 py-2 pl-4"
      >
        <FileTypeBadge extension={file.extension} />
        <span className="min-w-0 flex-1 break-words text-sm">{file.displayName}</span>
        <span className="shrink-0 text-xs text-ink-muted">{formatFileSize(file.sizeBytes)}</span>
      </a>
      <a
        href={repositoryUrls.download(file.path)}
        target="_blank"
        rel="noopener noreferrer"
        aria-label={`Raw file: ${file.name}`}
        className="inline-flex size-10 shrink-0 items-center justify-center rounded-lg text-ink-muted hover:bg-surface hover:text-ink"
      >
        <Icon name="download" size={16} />
      </a>
    </li>
  );
}
