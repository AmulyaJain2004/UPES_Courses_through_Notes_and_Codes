import type { AcademicYear, ContentIndex, Course, RepositoryFile } from "./types";

export interface FileLocation {
  file: RepositoryFile;
  course: Course;
}

/** Read-only lookups over the generated content index. */
export class ContentCatalog {
  private readonly coursesByRoute: Map<string, Course>;
  private readonly filesByPath: Map<string, FileLocation>;

  constructor(private readonly index: ContentIndex) {
    this.coursesByRoute = new Map(this.allCourses().map((course) => [course.route, course]));
    this.filesByPath = new Map(
      this.allCourses().flatMap((course) =>
        ContentCatalog.filesOf(course).map((file): [string, FileLocation] => [file.path, { file, course }]),
      ),
    );
  }

  private static filesOf(course: Course): RepositoryFile[] {
    const studyKitFiles = [course.studyKit.notes, course.studyKit.customPrompt, course.studyKit.links];
    return [
      ...course.sections.flatMap((section) => section.groups.flatMap((group) => group.files)),
      ...studyKitFiles.filter((file): file is RepositoryFile => file !== null),
    ];
  }

  /** The file at a repository path, with the course page it belongs to. */
  findFile(path: string): FileLocation | undefined {
    return this.filesByPath.get(path);
  }

  get years(): AcademicYear[] {
    return this.index.years;
  }

  get resources(): Course[] {
    return this.index.resources;
  }

  get training(): Course[] {
    return this.index.training;
  }

  get syllabusPath(): string | null {
    return this.index.syllabus?.path ?? null;
  }

  findYear(yearSlug: string): AcademicYear | undefined {
    return this.index.years.find((year) => year.slug === yearSlug);
  }

  findCourse(route: string): Course | undefined {
    return this.coursesByRoute.get(route.replace(/\/+$/, ""));
  }

  subjects(): Course[] {
    return this.index.years.flatMap((year) => year.semesters.flatMap((semester) => semester.courses));
  }

  allCourses(): Course[] {
    return [...this.subjects(), ...this.index.resources, ...this.index.training];
  }

  /** Subjects with no real material yet, earliest semester first. */
  subjectsNeedingContent(): Course[] {
    return this.subjects().filter((course) => course.needsContent);
  }

  totalFileCount(): number {
    return this.allCourses().reduce((total, course) => total + course.fileCount, 0);
  }
}
