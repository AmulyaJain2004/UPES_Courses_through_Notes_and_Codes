import type { AcademicYear, ContentIndex, Course } from "./types";

/** Read-only lookups over the generated content index. */
export class ContentCatalog {
  private readonly coursesByRoute: Map<string, Course>;

  constructor(private readonly index: ContentIndex) {
    this.coursesByRoute = new Map(this.allCourses().map((course) => [course.route, course]));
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
