import { getDocument, GlobalWorkerOptions, type PDFDocumentProxy, type RenderTask } from "pdfjs-dist";
import workerUrl from "pdfjs-dist/build/pdf.worker.min.mjs?url";
import { useEffect, useRef, useState } from "react";

import type { RepositoryFile } from "../../content/types";
import { rawFileUrl } from "../previewKinds";
import { PreviewFailed, PreviewLoading } from "../PreviewStatus";

GlobalWorkerOptions.workerSrc = workerUrl;

/** A4 proportions, used for pages until they are drawn. */
const PLACEHOLDER_WIDTH = 1000;
const PLACEHOLDER_HEIGHT = 1414;
/** Start drawing a page shortly before it scrolls into view. */
const PRELOAD_MARGIN = "800px 0px";

type LoadedDocument =
  | { status: "loading" }
  | { status: "loaded"; pdfDocument: PDFDocumentProxy }
  | { status: "failed" };

/** Draws one page to a canvas the first time it comes near the viewport. */
function PdfPage({ pdfDocument, pageNumber }: { pdfDocument: PDFDocumentProxy; pageNumber: number }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [isNearViewport, setIsNearViewport] = useState(false);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return undefined;
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry?.isIntersecting) {
          setIsNearViewport(true);
          observer.disconnect();
        }
      },
      { rootMargin: PRELOAD_MARGIN },
    );
    observer.observe(canvas);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!isNearViewport || !canvas) return undefined;

    let renderTask: RenderTask | null = null;
    let isCancelled = false;
    pdfDocument.getPage(pageNumber).then((page) => {
      if (isCancelled) return;
      const cssWidth = canvas.clientWidth || PLACEHOLDER_WIDTH;
      const scale = (cssWidth / page.getViewport({ scale: 1 }).width) * Math.min(window.devicePixelRatio || 1, 2);
      const viewport = page.getViewport({ scale });
      canvas.width = Math.floor(viewport.width);
      canvas.height = Math.floor(viewport.height);
      renderTask = page.render({ canvas, viewport });
      renderTask.promise.catch(() => {
        // Cancelled when the page leaves the screen or the viewer closes.
      });
    });
    return () => {
      isCancelled = true;
      renderTask?.cancel();
    };
  }, [isNearViewport, pdfDocument, pageNumber]);

  return (
    <canvas
      ref={canvasRef}
      width={PLACEHOLDER_WIDTH}
      height={PLACEHOLDER_HEIGHT}
      aria-label={`Page ${pageNumber}`}
      className="block h-auto w-full border border-line bg-white"
    />
  );
}

export default function PdfPreview({ file }: { file: RepositoryFile }) {
  const url = rawFileUrl(file.path);
  const [loaded, setLoaded] = useState<{ url: string; value: LoadedDocument } | null>(null);

  useEffect(() => {
    const loadingTask = getDocument({ url });
    let isCancelled = false;
    loadingTask.promise
      .then((pdfDocument) => {
        if (!isCancelled) setLoaded({ url, value: { status: "loaded", pdfDocument } });
      })
      .catch(() => {
        if (!isCancelled) setLoaded({ url, value: { status: "failed" } });
      });
    return () => {
      isCancelled = true;
      void loadingTask.destroy();
    };
  }, [url]);

  const documentState: LoadedDocument = loaded?.url === url ? loaded.value : { status: "loading" };
  if (documentState.status === "loading") return <PreviewLoading label="Loading PDF…" />;
  if (documentState.status === "failed") return <PreviewFailed message="This PDF could not be displayed." />;

  const { pdfDocument } = documentState;
  return (
    <div className="flex flex-col gap-3 bg-surface-muted p-2 sm:p-4">
      <p className="text-xs uppercase tracking-wider text-ink-muted">{pdfDocument.numPages} pages</p>
      {Array.from({ length: pdfDocument.numPages }, (_, index) => (
        <PdfPage key={index + 1} pdfDocument={pdfDocument} pageNumber={index + 1} />
      ))}
    </div>
  );
}
