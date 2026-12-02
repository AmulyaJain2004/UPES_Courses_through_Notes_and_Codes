import { CONTRIBUTING_URL } from "../../config/repository";
import { Icon } from "./Icon";

interface ContributeCalloutProps {
  title: string;
  description: string;
}

export function ContributeCallout({ title, description }: ContributeCalloutProps) {
  return (
    <aside className="flex flex-col gap-3 rounded-2xl border border-dashed border-accent/40 bg-accent-soft p-5 sm:flex-row sm:items-center sm:justify-between">
      <div className="flex flex-col gap-1">
        <h2 className="text-base font-semibold">{title}</h2>
        <p className="text-sm leading-relaxed text-ink-muted">{description}</p>
      </div>
      <a
        href={CONTRIBUTING_URL}
        target="_blank"
        rel="noopener noreferrer"
        className="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-xl bg-accent px-4 text-sm font-semibold text-on-accent hover:opacity-90"
      >
        <Icon name="plus" size={16} />
        Contribute
      </a>
    </aside>
  );
}
