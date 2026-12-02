import { CONTRIBUTING_URL } from "../../config/repository";
import { ACCENT_BUTTON } from "./Buttons";
import { Icon } from "./Icon";

interface ContributeCalloutProps {
  title: string;
  description: string;
}

export function ContributeCallout({ title, description }: ContributeCalloutProps) {
  return (
    <aside className="flex flex-col gap-4 border border-line bg-surface-gradient p-5 sm:flex-row sm:items-center sm:justify-between sm:p-6">
      <div className="flex flex-col gap-1">
        <h2 className="text-base font-bold">{title}</h2>
        <p className="leading-relaxed text-ink-muted">{description}</p>
      </div>
      <a href={CONTRIBUTING_URL} target="_blank" rel="noopener noreferrer" className={ACCENT_BUTTON}>
        <Icon name="plus" size={16} />
        Contribute
      </a>
    </aside>
  );
}
