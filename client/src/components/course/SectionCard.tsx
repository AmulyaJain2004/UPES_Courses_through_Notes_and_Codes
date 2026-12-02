import type { FileGroup, Section } from "../../content/types";
import { formatFileCount } from "../../utils/format";
import { Icon } from "../ui/Icon";
import { FileRow } from "./FileRow";

/** Groups beyond this many start collapsed, so long sections stay scannable. */
const GROUPS_OPEN_BY_DEFAULT = 3;

function FileList({ group }: { group: FileGroup }) {
  return (
    <ul className="divide-y divide-line/70">
      {group.files.map((file) => (
        <FileRow key={file.path} file={file} />
      ))}
    </ul>
  );
}

function CollapsibleGroup({ group, isOpenByDefault }: { group: FileGroup; isOpenByDefault: boolean }) {
  return (
    <details open={isOpenByDefault} className="group/details border-t border-line first:border-t-0">
      <summary className="flex min-h-12 cursor-pointer items-center justify-between gap-3 px-4 py-2 hover:bg-surface-muted">
        <span className="text-sm font-semibold">{group.title}</span>
        <span className="flex items-center gap-2 text-xs text-ink-muted">
          {formatFileCount(group.files.length)}
          <Icon name="chevronDown" size={16} className="transition-transform group-open/details:rotate-180" />
        </span>
      </summary>
      <div className="border-t border-line/70">
        <FileList group={group} />
      </div>
    </details>
  );
}

export function SectionCard({ section }: { section: Section }) {
  const titledGroups = section.groups.filter((group) => group.title !== null);
  const looseGroup = section.groups.find((group) => group.title === null);
  const openGroupsByDefault = titledGroups.length <= GROUPS_OPEN_BY_DEFAULT;

  return (
    <section id={section.slug} className="scroll-mt-24">
      {section.title && (
        <div className="mb-2 flex items-baseline justify-between px-1">
          <h2 className="text-lg font-semibold">{section.title}</h2>
          <span className="text-sm text-ink-muted">{formatFileCount(section.fileCount)}</span>
        </div>
      )}
      <div className="overflow-hidden rounded-2xl border border-line bg-surface">
        {looseGroup && <FileList group={looseGroup} />}
        {titledGroups.map((group) => (
          <CollapsibleGroup key={group.title} group={group} isOpenByDefault={openGroupsByDefault} />
        ))}
      </div>
    </section>
  );
}
