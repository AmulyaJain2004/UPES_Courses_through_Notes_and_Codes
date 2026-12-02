import { useState } from "react";
import { useDirectoryEntries } from "../../hooks/useDirectoryEntries";
import DirectoryEntryList from "./DirectoryEntryList";

/** A top-level card (an academic year or a resource category) for one folder. */
function SectionCard({ entry, title }) {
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
    <div className="year-card">
      <button type="button" className="year-header" onClick={toggleExpanded} aria-expanded={isExpanded}>
        <h3>{title}</h3>
        <span className="toggle-icon">{isExpanded ? "▼" : "▶"}</span>
      </button>
      {isExpanded && (
        <div className="year-content">
          {isLoading && <p className="folder-status">Loading…</p>}
          {errorMessage && <p className="folder-status folder-status-error">{errorMessage}</p>}
          {!isLoading && !errorMessage && <DirectoryEntryList entries={entries} />}
        </div>
      )}
    </div>
  );
}

export default SectionCard;
