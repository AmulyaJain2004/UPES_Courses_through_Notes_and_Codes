import type { RepositoryFile } from "../../content/types";
import { MarkdownBody } from "../MarkdownBody";
import { rawFileUrl } from "../previewKinds";
import { PreviewFailed, PreviewLoading } from "../PreviewStatus";
import { useRemoteText } from "../useRemoteText";

export default function MarkdownPreview({ file }: { file: RepositoryFile }) {
  const remoteText = useRemoteText(rawFileUrl(file.path));
  if (remoteText.status === "loading") return <PreviewLoading />;
  if (remoteText.status === "failed") return <PreviewFailed message={remoteText.message} />;

  return (
    <div className="px-5 py-6 sm:px-8">
      <MarkdownBody markdown={remoteText.text} filePath={file.path} />
    </div>
  );
}
