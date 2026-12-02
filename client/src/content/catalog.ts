import generatedIndex from "../generated/content-index.json";
import { ContentCatalog } from "./ContentCatalog";
import { ContentSearch, type SearchResult } from "./ContentSearch";
import type { ContentIndex } from "./types";

/** App-wide catalog over the content index generated at build time. */
export const contentCatalog = new ContentCatalog(generatedIndex as unknown as ContentIndex);

let contentSearch: ContentSearch | null = null;

/** The search index is built on the first search, not on page load. */
export function searchContent(query: string): SearchResult[] {
  contentSearch ??= new ContentSearch(contentCatalog.allCourses());
  return contentSearch.search(query);
}
