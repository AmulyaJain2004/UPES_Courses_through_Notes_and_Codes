import { requestJson } from "./apiClient";

/**
 * Lists the entries of a repository folder ("" is the repository root).
 * Each entry: { name, path, type: "dir" | "file", size, html_url, download_url }.
 */
export function fetchDirectoryEntries(directoryPath = "") {
  const query = new URLSearchParams({ dir_path: directoryPath });
  return requestJson(`/github-contents/?${query}`);
}
