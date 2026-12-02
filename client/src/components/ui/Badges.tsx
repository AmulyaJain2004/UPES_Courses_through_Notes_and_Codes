const BADGE_BASE =
  "inline-flex items-center whitespace-nowrap border px-2 py-0.5 font-mono text-[11px] font-semibold uppercase tracking-wider";

export function SemesterBadge({ semesterNumber, label }: { semesterNumber: number; label?: string }) {
  return (
    <span className={`${BADGE_BASE} border-line-strong bg-surface-muted text-ink`}>{label ?? `Sem ${semesterNumber}`}</span>
  );
}

/** Gold, because it marks where contributions are needed most. */
export function NeedsNotesBadge() {
  return <span className={`${BADGE_BASE} border-accent/50 bg-accent-soft text-accent-ink`}>Needs notes</span>;
}

const FILE_TYPE_LABELS: Record<string, string> = {
  ipynb: "NB",
  pptx: "PPT",
  docx: "DOC",
  jpeg: "JPG",
};

export function FileTypeBadge({ extension }: { extension: string }) {
  const label = (FILE_TYPE_LABELS[extension] ?? extension.slice(0, 4)) || "FILE";
  return (
    <span className="inline-flex w-12 shrink-0 justify-center border border-line bg-surface-muted py-0.5 font-mono text-[11px] font-semibold uppercase text-ink-muted">
      {label}
    </span>
  );
}
