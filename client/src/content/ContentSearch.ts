import type { Course, RepositoryFile } from "./types";

export type SearchResult =
  | { kind: "course"; key: string; course: Course }
  | { kind: "file"; key: string; course: Course; file: RepositoryFile };

interface SearchDocument {
  searchableText: string;
  titleText: string;
  result: SearchResult;
}

const DEFAULT_RESULT_LIMIT = 40;

/** "Experiment-3/PrimeNum.java" → "experiment 3 primenum java" */
function normalize(text: string): string {
  return text
    .toLowerCase()
    .replace(/[_\-./\\&()]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

/**
 * In-memory search over course titles and file names. The whole catalog is a
 * few hundred documents, so a linear scan per keystroke is instant.
 */
export class ContentSearch {
  private readonly documents: SearchDocument[];

  constructor(courses: Course[]) {
    this.documents = courses.flatMap((course) => [
      this.courseDocument(course),
      ...course.sections.flatMap((section) =>
        section.groups.flatMap((group) => group.files.map((file) => this.fileDocument(course, file))),
      ),
    ]);
  }

  search(query: string, limit = DEFAULT_RESULT_LIMIT): SearchResult[] {
    const queryTerms = normalize(query).split(" ").filter(Boolean);
    if (queryTerms.length === 0) return [];

    return this.documents
      .filter((document) => queryTerms.every((term) => document.searchableText.includes(term)))
      .map((document) => ({ document, rank: this.rank(document, queryTerms) }))
      .sort((first, second) => second.rank - first.rank)
      .slice(0, limit)
      .map(({ document }) => document.result);
  }

  /** Courses before files; matches at the start of a title before matches inside it. */
  private rank(document: SearchDocument, queryTerms: string[]): number {
    const courseBonus = document.result.kind === "course" ? 100 : 0;
    const titleMatches = queryTerms.filter((term) => document.titleText.includes(term)).length;
    const prefixBonus = document.titleText.startsWith(queryTerms[0] ?? "") ? 10 : 0;
    return courseBonus + titleMatches * 5 + prefixBonus;
  }

  private courseDocument(course: Course): SearchDocument {
    const titleText = normalize(course.title);
    return {
      titleText,
      searchableText: normalize(`${course.title} ${course.folderPath} ${course.semesterTitle ?? ""}`),
      result: { kind: "course", key: course.route, course },
    };
  }

  private fileDocument(course: Course, file: RepositoryFile): SearchDocument {
    const titleText = normalize(file.displayName);
    return {
      titleText,
      searchableText: normalize(`${file.displayName} ${course.title}`),
      result: { kind: "file", key: file.path, course, file },
    };
  }
}
