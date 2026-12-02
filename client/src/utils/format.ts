const UNITS = ["B", "KB", "MB", "GB"] as const;

/** 1536 → "1.5 KB" */
export function formatFileSize(sizeBytes: number): string {
  let size = sizeBytes;
  let unitIndex = 0;
  while (size >= 1024 && unitIndex < UNITS.length - 1) {
    size /= 1024;
    unitIndex += 1;
  }
  const rounded = size >= 10 || unitIndex === 0 ? Math.round(size) : Math.round(size * 10) / 10;
  return `${rounded} ${UNITS[unitIndex]}`;
}

/** 1 → "1 file", 3 → "3 files" */
export function formatFileCount(fileCount: number): string {
  return fileCount === 1 ? "1 file" : `${fileCount} files`;
}
