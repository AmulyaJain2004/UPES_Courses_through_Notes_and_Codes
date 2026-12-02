import ReactMarkdown, { defaultUrlTransform } from "react-markdown";
import remarkGfm from "remark-gfm";

import { repositoryUrls } from "../content/repositoryUrls";

const ABSOLUTE_URL = /^(?:[a-z][a-z0-9+.-]*:|#|\/\/)/i;

function safelyDecode(urlPath: string): string {
  try {
    return decodeURIComponent(urlPath);
  } catch {
    return urlPath;
  }
}

/** Resolves "./img/a.png" or "../Unit2.md" against the folder of the file being viewed. */
function resolveRepositoryPath(relativeUrl: string, fromFilePath: string): string {
  const segments = fromFilePath.split("/").slice(0, -1);
  for (const part of relativeUrl.split("/")) {
    if (part === "..") segments.pop();
    else if (part !== "." && part !== "") segments.push(part);
  }
  return segments.join("/");
}

/**
 * Renders Markdown safely: raw HTML in the source is not rendered, and
 * relative links and images point back into the repository.
 */
export function MarkdownBody({ markdown, filePath }: { markdown: string; filePath: string }) {
  const transformUrl = (url: string, key: string): string => {
    if (ABSOLUTE_URL.test(url)) return defaultUrlTransform(url);
    const [pathPart = "", hash] = url.split("#");
    const repositoryPath = resolveRepositoryPath(safelyDecode(pathPart), filePath);
    const resolved = key === "src" ? repositoryUrls.download(repositoryPath) : repositoryUrls.view(repositoryPath);
    return hash ? `${resolved}#${hash}` : resolved;
  };

  return (
    <div className="prose prose-site max-w-none">
      <ReactMarkdown remarkPlugins={[remarkGfm]} urlTransform={transformUrl}>
        {markdown}
      </ReactMarkdown>
    </div>
  );
}
