import generatedIndex from "../generated/content-index.json";
import { ContentCatalog } from "./ContentCatalog";
import { ContentSearch } from "./ContentSearch";
import type { ContentIndex } from "./types";

/** App-wide singletons over the content index generated at build time. */
export const contentCatalog = new ContentCatalog(generatedIndex as unknown as ContentIndex);
export const contentSearch = new ContentSearch(contentCatalog.allCourses());
