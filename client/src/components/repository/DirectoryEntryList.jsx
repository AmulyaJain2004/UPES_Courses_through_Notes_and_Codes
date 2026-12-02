import FileLink from "./FileLink";
import FolderNode from "./FolderNode";

/** Renders folders as expandable nodes and files as links, at one nesting level. */
function DirectoryEntryList({ entries, level = 0 }) {
  return entries.map((entry) =>
    entry.type === "dir" ? (
      <FolderNode key={entry.path} entry={entry} level={level} />
    ) : (
      <FileLink key={entry.path} entry={entry} level={level} />
    )
  );
}

export default DirectoryEntryList;
