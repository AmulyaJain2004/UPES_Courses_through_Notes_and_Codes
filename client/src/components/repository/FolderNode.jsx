import { useState } from "react";
import { useDirectoryEntries } from "../../hooks/useDirectoryEntries";
import DirectoryEntryList from "./DirectoryEntryList";
import { indentationStyle } from "./indentation";

/** A collapsible folder that loads its own entries the first time it is opened. */
function FolderNode({ entry, level = 0 }) {
  const [isExpanded, setIsExpanded] = useState(false);
  const [hasBeenOpened, setHasBeenOpened] = useState(false);
  const { entries, isLoading, errorMessage } = useDirectoryEntries(entry.path, {
    isEnabled: hasBeenOpened,
  });

  const toggleExpanded = () => {
    setHasBeenOpened(true);
    setIsExpanded((wasExpanded) => !wasExpanded);
  };

  return (
    <div className="folder-item" style={indentationStyle(level)}>
      <button type="button" className="folder-header" onClick={toggleExpanded} aria-expanded={isExpanded}>
        <span className="folder-icon">{isExpanded ? "📂" : "📁"}</span>
        <span className="folder-name">{entry.name}</span>
        <span className="expand-icon">{isExpanded ? "▼" : "▶"}</span>
      </button>
      {isExpanded && (
        <div className="folder-contents">
          {isLoading && <p className="folder-status">Loading…</p>}
          {errorMessage && <p className="folder-status folder-status-error">{errorMessage}</p>}
          {!isLoading && !errorMessage && <DirectoryEntryList entries={entries} level={level + 1} />}
        </div>
      )}
    </div>
  );
}

export default FolderNode;
