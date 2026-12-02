import type { RepositoryFile } from "../../content/types";
import { CodeBlock } from "../CodeBlock";
import { MarkdownBody } from "../MarkdownBody";
import { rawFileUrl } from "../previewKinds";
import { PreviewFailed, PreviewLoading } from "../PreviewStatus";
import { useRemoteText } from "../useRemoteText";

/** The parts of the Jupyter nbformat 4 schema this viewer renders. */
type MultilineText = string | string[];

interface NotebookOutput {
  output_type: "stream" | "execute_result" | "display_data" | "error";
  text?: MultilineText;
  data?: Record<string, MultilineText>;
  ename?: string;
  evalue?: string;
}

interface NotebookCell {
  cell_type: "markdown" | "code" | "raw";
  source: MultilineText;
  outputs?: NotebookOutput[];
}

interface Notebook {
  cells: NotebookCell[];
  metadata?: { language_info?: { name?: string }; kernelspec?: { language?: string } };
}

const MAX_OUTPUT_LINES = 200;

function joinText(text: MultilineText | undefined): string {
  return Array.isArray(text) ? text.join("") : (text ?? "");
}

function truncateLines(text: string): string {
  const lines = text.split("\n");
  if (lines.length <= MAX_OUTPUT_LINES) return text;
  return `${lines.slice(0, MAX_OUTPUT_LINES).join("\n")}\n… ${lines.length - MAX_OUTPUT_LINES} more lines`;
}

function CellOutput({ output }: { output: NotebookOutput }) {
  if (output.output_type === "error") {
    return <pre className="overflow-x-auto px-4 py-2 text-[13px] text-accent-ink">{`${output.ename}: ${output.evalue}`}</pre>;
  }

  const pngImage = output.data?.["image/png"];
  if (pngImage) {
    return <img src={`data:image/png;base64,${joinText(pngImage).trim()}`} alt="Cell output" className="max-w-full bg-white p-2" />;
  }

  // HTML outputs (pandas tables, widgets) are shown as their plain-text version, never as raw HTML.
  const text = output.output_type === "stream" ? joinText(output.text) : joinText(output.data?.["text/plain"]);
  if (!text) return null;
  return <pre className="overflow-x-auto px-4 py-2 text-[13px] text-ink-muted">{truncateLines(text)}</pre>;
}

function NotebookCellView({ cell, language, filePath }: { cell: NotebookCell; language: string; filePath: string }) {
  const source = joinText(cell.source);
  if (!source.trim() && !cell.outputs?.length) return null;

  if (cell.cell_type === "markdown") return <MarkdownBody markdown={source} filePath={filePath} />;

  return (
    <div className="border border-line">
      {source.trim() && <CodeBlock code={source} language={cell.cell_type === "code" ? language : "plaintext"} />}
      {cell.outputs && cell.outputs.length > 0 && (
        <div className="border-t border-line bg-surface">
          {cell.outputs.map((output, index) => (
            <CellOutput key={index} output={output} />
          ))}
        </div>
      )}
    </div>
  );
}

export default function NotebookPreview({ file }: { file: RepositoryFile }) {
  const remoteText = useRemoteText(rawFileUrl(file.path));
  if (remoteText.status === "loading") return <PreviewLoading />;
  if (remoteText.status === "failed") return <PreviewFailed message={remoteText.message} />;

  let notebook: Notebook;
  try {
    notebook = JSON.parse(remoteText.text) as Notebook;
  } catch {
    return <PreviewFailed message="This notebook file could not be read." />;
  }
  const language = notebook.metadata?.language_info?.name ?? notebook.metadata?.kernelspec?.language ?? "python";

  return (
    <div className="flex flex-col gap-4 px-4 py-6 sm:px-6">
      {(notebook.cells ?? []).map((cell, index) => (
        <NotebookCellView key={index} cell={cell} language={language} filePath={file.path} />
      ))}
    </div>
  );
}
