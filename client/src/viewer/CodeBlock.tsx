import { useMemo } from "react";

import { highlightCode } from "./highlight";

export function CodeBlock({ code, language }: { code: string; language: string }) {
  const highlightedHtml = useMemo(() => highlightCode(code, language), [code, language]);
  return (
    <pre className="overflow-x-auto bg-surface-muted p-4 text-[13px] leading-relaxed">
      {/* highlight.js output is escaped source with <span> tokens only. */}
      <code className="hljs" dangerouslySetInnerHTML={{ __html: highlightedHtml }} />
    </pre>
  );
}
