import type { RepositoryFile } from "../../content/types";
import { rawFileUrl } from "../previewKinds";

export default function ImagePreview({ file }: { file: RepositoryFile }) {
  return (
    <div className="flex justify-center bg-surface-muted p-4">
      <img src={rawFileUrl(file.path)} alt={file.name} className="max-h-[80dvh] max-w-full bg-white" />
    </div>
  );
}
