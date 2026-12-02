import type { ReactNode } from "react";
import { Link } from "react-router-dom";

import { repositoryUrls } from "../../content/repositoryUrls";
import type { RepositoryFile } from "../../content/types";
import { useIsHydrated } from "../../hooks/useIsHydrated";
import { canPreview, viewerRoute } from "../../viewer/previewKinds";

interface RepositoryFileLinkProps {
  file: RepositoryFile;
  className?: string;
  children: ReactNode;
}

/**
 * Progressive enhancement: the pre-rendered HTML (and the site without
 * JavaScript) links to the file on GitHub; once the app is running, files the
 * site can preview open in its own viewer instead.
 */
export function RepositoryFileLink({ file, className, children }: RepositoryFileLinkProps) {
  const isHydrated = useIsHydrated();

  if (isHydrated && canPreview(file)) {
    return (
      <Link to={viewerRoute(file.path)} className={className}>
        {children}
      </Link>
    );
  }
  return (
    <a href={repositoryUrls.view(file.path)} target="_blank" rel="noopener noreferrer" className={className}>
      {children}
    </a>
  );
}
