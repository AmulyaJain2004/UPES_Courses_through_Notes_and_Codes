const ICON_BY_EXTENSION = {
  pdf: "📄",
  doc: "📝",
  docx: "📝",
  ppt: "📊",
  pptx: "📊",
  zip: "🗜️",
  rar: "🗜️",
  py: "🐍",
  ipynb: "📓",
  js: "💛",
  java: "☕",
  cpp: "⚙️",
  c: "⚙️",
  html: "🌐",
  css: "🎨",
  md: "📋",
};

const DEFAULT_FILE_ICON = "📎";

export function getFileIcon(fileName) {
  const extension = fileName.split(".").pop().toLowerCase();
  return ICON_BY_EXTENSION[extension] || DEFAULT_FILE_ICON;
}
