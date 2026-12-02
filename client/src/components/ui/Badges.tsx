/** Colour per semester, so a semester is recognisable at a glance across pages. */
const SEMESTER_TONES: Record<number, string> = {
  1: "bg-sky-100 text-sky-800 dark:bg-sky-400/15 dark:text-sky-300",
  2: "bg-violet-100 text-violet-800 dark:bg-violet-400/15 dark:text-violet-300",
  3: "bg-blue-100 text-blue-800 dark:bg-blue-400/15 dark:text-blue-300",
  4: "bg-amber-100 text-amber-900 dark:bg-amber-400/15 dark:text-amber-300",
  5: "bg-emerald-100 text-emerald-800 dark:bg-emerald-400/15 dark:text-emerald-300",
  6: "bg-rose-100 text-rose-800 dark:bg-rose-400/15 dark:text-rose-300",
  7: "bg-teal-100 text-teal-800 dark:bg-teal-400/15 dark:text-teal-300",
  8: "bg-slate-200 text-slate-800 dark:bg-slate-400/15 dark:text-slate-300",
};

const BADGE_BASE = "inline-flex items-center rounded-full px-2.5 py-1 text-xs font-semibold whitespace-nowrap";

export function SemesterBadge({ semesterNumber, label }: { semesterNumber: number; label?: string }) {
  const tone = SEMESTER_TONES[semesterNumber] ?? SEMESTER_TONES[8];
  return <span className={`${BADGE_BASE} ${tone}`}>{label ?? `Sem ${semesterNumber}`}</span>;
}

export function NeedsNotesBadge() {
  return <span className={`${BADGE_BASE} bg-warning-soft text-warning-ink`}>Needs notes</span>;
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
    <span className="inline-flex w-12 shrink-0 justify-center rounded-md bg-surface-muted py-1 font-mono text-[11px] font-semibold uppercase text-ink-muted">
      {label}
    </span>
  );
}
