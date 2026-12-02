import { getFileIcon } from "../../utils/fileIcons";
import { indentationStyle } from "./indentation";

function FileLink({ entry, level = 0 }) {
  return (
    <a
      href={entry.html_url}
      target="_blank"
      rel="noopener noreferrer"
      className="file-item"
      style={indentationStyle(level)}
    >
      <span className="file-icon">{getFileIcon(entry.name)}</span>
      <span className="file-name">{entry.name}</span>
    </a>
  );
}

export default FileLink;
