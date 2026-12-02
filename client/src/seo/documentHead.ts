import { createContext, useContext, useEffect } from "react";

import { SITE_FULL_NAME, SITE_NAME } from "../config/site";

export interface DocumentHead {
  title: string;
  description: string;
}

export const DEFAULT_DESCRIPTION =
  "Free, open-source notes, lab experiments, class code and slides for every UPES B.Tech CSE course, shared by students.";

/** Receives the rendered page's head during pre-rendering (see entry-server.tsx). */
export class DocumentHeadCollector {
  private collectedHead: DocumentHead = { title: SITE_FULL_NAME, description: DEFAULT_DESCRIPTION };

  report(head: DocumentHead): void {
    this.collectedHead = head;
  }

  get head(): DocumentHead {
    return this.collectedHead;
  }
}

/** Holds a collector while pre-rendering; null in the browser. */
export const DocumentHeadContext = createContext<DocumentHeadCollector | null>(null);

export function useDocumentHead({ title, description }: { title: string | null; description?: string }): void {
  const headCollector = useContext(DocumentHeadContext);
  const fullTitle = title ? `${title} · ${SITE_NAME}` : SITE_FULL_NAME;
  const fullDescription = description ?? DEFAULT_DESCRIPTION;

  headCollector?.report({ title: fullTitle, description: fullDescription });

  useEffect(() => {
    document.title = fullTitle;
    document.querySelector('meta[name="description"]')?.setAttribute("content", fullDescription);
  }, [fullTitle, fullDescription]);
}
