import type { RepositoryFile } from "../../content/types";
import { CodeBlock } from "../CodeBlock";
import { languageForExtension } from "../highlight";
import { rawFileUrl } from "../previewKinds";
import { PreviewFailed, PreviewLoading } from "../PreviewStatus";
import { useRemoteText } from "../useRemoteText";

export default function CodePreview({ file }: { file: RepositoryFile }) {
  const remoteText = useRemoteText(rawFileUrl(file.path));
  if (remoteText.status === "loading") return <PreviewLoading />;
  if (remoteText.status === "failed") return <PreviewFailed message={remoteText.message} />;

  return <CodeBlock code={remoteText.text} language={languageForExtension(file.extension)} />;
}
