import { useEffect } from "react";

const SITE_NAME = "UPES Notes";

export function useDocumentTitle(pageTitle: string | null): void {
  useEffect(() => {
    document.title = pageTitle ? `${pageTitle} · ${SITE_NAME}` : `${SITE_NAME} — notes, lab code and slides for UPES CSE`;
  }, [pageTitle]);
}
