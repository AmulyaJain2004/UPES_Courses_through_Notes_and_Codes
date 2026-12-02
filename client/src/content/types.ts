/**
 * The site's content model, generated at build time from the repository tree.
 *
 *   ContentIndex
 *   ├── years[]     AcademicYear → Semester → Course
 *   ├── resources[] Course (one per Important_Resources category)
 *   └── training[]  Course (ML/DL intensive training)
 *
 * A Course is anything with its own page: a subject, a resource category or a
 * training program. Its files are grouped into Sections → FileGroups.
 */

/** One file as listed by `git ls-tree` or the GitHub tree API. */
export interface RepositoryTreeEntry {
  path: string;
  sizeBytes: number;
}

export interface RepositoryFile {
  name: string;
  /** Path relative to its group, e.g. "src/Main.java" when nested deeper. */
  displayName: string;
  path: string;
  extension: string;
  sizeBytes: number;
}

export interface FileGroup {
  /** `null` for files that sit directly in the section folder. */
  title: string | null;
  files: RepositoryFile[];
}

export interface Section {
  slug: string;
  /** `null` for files that sit directly in the course folder. */
  title: string | null;
  groups: FileGroup[];
  fileCount: number;
}

export type CourseKind = "subject" | "resource" | "training";

export interface Breadcrumb {
  label: string;
  route: string;
}

export interface Course {
  kind: CourseKind;
  slug: string;
  title: string;
  route: string;
  folderPath: string;
  breadcrumbs: Breadcrumb[];
  /** Semester number for subjects, used for colour coding; `null` otherwise. */
  semesterNumber: number | null;
  semesterTitle: string | null;
  sections: Section[];
  fileCount: number;
  /** True when the course has (almost) no real material yet. */
  needsContent: boolean;
}

export interface Semester {
  slug: string;
  title: string;
  number: number;
  isSpecialization: boolean;
  courses: Course[];
}

export interface AcademicYear {
  slug: string;
  title: string;
  number: number;
  route: string;
  semesters: Semester[];
  fileCount: number;
}

export interface ContentIndex {
  generatedAt: string;
  years: AcademicYear[];
  resources: Course[];
  training: Course[];
  syllabus: RepositoryFile | null;
}
