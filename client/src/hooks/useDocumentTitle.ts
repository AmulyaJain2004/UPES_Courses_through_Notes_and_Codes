import { useEffect } from "react";

import { SITE_FULL_NAME, SITE_NAME } from "../config/site";

export function useDocumentTitle(pageTitle: string | null): void {
  useEffect(() => {
    document.title = pageTitle ? `${pageTitle} · ${SITE_NAME}` : SITE_FULL_NAME;
  }, [pageTitle]);
}
