import { compareNaturally, fileExtension, toDisplayTitle, toSlug } from "./naming";
import type {
  AcademicYear,
  Breadcrumb,
  ContentIndex,
  Course,
  CourseKind,
  FileGroup,
  RepositoryFile,
  RepositoryTreeEntry,
  Section,
  Semester,
  StudyKit,
} from "./types";

/** Files this small are empty placeholders ("file1", blank README.md). */
export const PLACEHOLDER_MAX_BYTES = 15;
/** A course with this many real files or fewer is flagged as needing content. */
export const NEEDS_CONTENT_MAX_FILES = 1;

const YEAR_FOLDER_PATTERN = /^(\d)(?:st|nd|rd|th)-year$/i;
const SEMESTER_FOLDER_PATTERN = /^Semester-(\d+)(-Specializations)?$/i;
const RESOURCES_FOLDER = "Important_Resources";
const TRAINING_FOLDER = "ML-DL-Intensive_Training";
const SYLLABUS_FOLDER = `${RESOURCES_FOLDER}/Syllabus`;

/** Each subject's curated material lives here; everything else is its archive. */
export const STUDY_KIT_FOLDER = "Study_Kit";
const STUDY_KIT_FILE_NAMES: Record<keyof StudyKit, string> = {
  notes: "notes.md",
  customPrompt: "study-prompt.md",
  links: "links.md",
};

/** A folder of the repository tree, built from the flat list of file paths. */
class FolderNode {
  readonly folders = new Map<string, FolderNode>();
  readonly files: RepositoryTreeEntry[] = [];

  constructor(
    readonly name: string,
    readonly path: string,
  ) {}

  static fromEntries(entries: RepositoryTreeEntry[]): FolderNode {
    const root = new FolderNode("", "");
    for (const entry of entries) {
      const segments = entry.path.split("/");
      let folder: FolderNode = root;
      for (const segment of segments.slice(0, -1)) folder = folder.childFolder(segment);
      folder.files.push(entry);
    }
    return root;
  }

  childFolder(name: string): FolderNode {
    let child = this.folders.get(name);
    if (!child) {
      child = new FolderNode(name, this.path ? `${this.path}/${name}` : name);
      this.folders.set(name, child);
    }
    return child;
  }

  sortedFolders(): FolderNode[] {
    return [...this.folders.values()].sort((first, second) => compareNaturally(first.name, second.name));
  }

  /** Every file in this folder and below, depth first. */
  allFiles(): RepositoryTreeEntry[] {
    return [...this.files, ...this.sortedFolders().flatMap((folder) => folder.allFiles())];
  }
}

function isRealFile(entry: RepositoryTreeEntry): boolean {
  return entry.sizeBytes > PLACEHOLDER_MAX_BYTES;
}

function ordinalSuffix(number: number): string {
  if (number === 1) return "st";
  if (number === 2) return "nd";
  if (number === 3) return "rd";
  return "th";
}

interface CourseLocation {
  kind: CourseKind;
  route: string;
  breadcrumbs: Breadcrumb[];
  semesterNumber: number | null;
  semesterTitle: string | null;
}

export class ContentIndexBuilder {
  constructor(private readonly generatedAt: Date = new Date()) {}

  build(entries: RepositoryTreeEntry[]): ContentIndex {
    const root = FolderNode.fromEntries(entries);
    return {
      generatedAt: this.generatedAt.toISOString(),
      years: this.buildYears(root),
      resources: this.buildResources(root),
      training: this.buildTraining(root),
      syllabus: this.findSyllabus(root),
    };
  }

  private buildYears(root: FolderNode): AcademicYear[] {
    return root
      .sortedFolders()
      .filter((folder) => YEAR_FOLDER_PATTERN.test(folder.name))
      .map((yearFolder) => {
        const number = Number(YEAR_FOLDER_PATTERN.exec(yearFolder.name)?.[1]);
        const slug = toSlug(yearFolder.name);
        const year: AcademicYear = {
          slug,
          title: `${number}${ordinalSuffix(number)} year`,
          number,
          route: `/${slug}`,
          semesters: [],
          fileCount: 0,
        };
        year.semesters = this.buildSemesters(yearFolder, year);
        year.fileCount = year.semesters
          .flatMap((semester) => semester.courses)
          .reduce((total, course) => total + course.fileCount, 0);
        return year;
      });
  }

  private buildSemesters(yearFolder: FolderNode, year: AcademicYear): Semester[] {
    return yearFolder
      .sortedFolders()
      .filter((folder) => SEMESTER_FOLDER_PATTERN.test(folder.name))
      .map((semesterFolder) => {
        const match = SEMESTER_FOLDER_PATTERN.exec(semesterFolder.name);
        const number = Number(match?.[1]);
        const isSpecialization = Boolean(match?.[2]);
        const slug = toSlug(semesterFolder.name);
        const title = isSpecialization
          ? `Semester ${number} · Specializations`
          : `Semester ${number}`;

        const courses = semesterFolder.sortedFolders().map((courseFolder) =>
          this.buildCourse(courseFolder, {
            kind: "subject",
            route: `${year.route}/${slug}/${toSlug(courseFolder.name)}`,
            breadcrumbs: [
              { label: year.title, route: year.route },
              { label: title, route: `${year.route}#${slug}` },
            ],
            semesterNumber: number,
            semesterTitle: title,
          }),
        );
        courses.sort((first, second) => compareNaturally(first.title, second.title));
        return { slug, title, number, isSpecialization, courses };
      })
      .sort(
        (first, second) =>
          first.number - second.number || Number(first.isSpecialization) - Number(second.isSpecialization),
      );
  }

  private buildResources(root: FolderNode): Course[] {
    const resourcesFolder = root.folders.get(RESOURCES_FOLDER);
    if (!resourcesFolder) return [];
    return resourcesFolder.sortedFolders().map((categoryFolder) =>
      this.buildCourse(categoryFolder, {
        kind: "resource",
        route: `/resources/${toSlug(categoryFolder.name)}`,
        breadcrumbs: [{ label: "Resources", route: "/resources" }],
        semesterNumber: null,
        semesterTitle: null,
      }),
    );
  }

  private buildTraining(root: FolderNode): Course[] {
    const trainingFolder = root.folders.get(TRAINING_FOLDER);
    if (!trainingFolder) return [];
    return [
      this.buildCourse(trainingFolder, {
        kind: "training",
        route: `/training/${toSlug(trainingFolder.name)}`,
        breadcrumbs: [],
        semesterNumber: null,
        semesterTitle: null,
      }),
    ];
  }

  private findSyllabus(root: FolderNode): RepositoryFile | null {
    const [resourcesName, syllabusName] = SYLLABUS_FOLDER.split("/") as [string, string];
    const syllabusFolder = root.folders.get(resourcesName)?.folders.get(syllabusName);
    const syllabusEntry = syllabusFolder?.files.find((entry) => fileExtension(entry.path) === "pdf");
    return syllabusEntry ? this.toRepositoryFile(syllabusEntry, syllabusFolder!.path) : null;
  }

  private buildCourse(courseFolder: FolderNode, location: CourseLocation): Course {
    const sections = this.buildSections(courseFolder);
    const studyKit = this.buildStudyKit(courseFolder.folders.get(STUDY_KIT_FOLDER));
    const fileCount = sections.reduce((total, section) => total + section.fileCount, 0);
    return {
      ...location,
      slug: toSlug(courseFolder.name),
      title: toDisplayTitle(courseFolder.name),
      folderPath: courseFolder.path,
      sections,
      studyKit,
      fileCount,
      needsContent: fileCount <= NEEDS_CONTENT_MAX_FILES && studyKit.notes === null,
    };
  }

  private buildStudyKit(studyKitFolder: FolderNode | undefined): StudyKit {
    const findFile = (fileName: string): RepositoryFile | null => {
      const entry = studyKitFolder?.files.find(
        (candidate) => isRealFile(candidate) && candidate.path.toLowerCase().endsWith(`/${fileName}`),
      );
      return entry && studyKitFolder ? this.toRepositoryFile(entry, studyKitFolder.path) : null;
    };
    return {
      notes: findFile(STUDY_KIT_FILE_NAMES.notes),
      customPrompt: findFile(STUDY_KIT_FILE_NAMES.customPrompt),
      links: findFile(STUDY_KIT_FILE_NAMES.links),
    };
  }

  /** Files in the course folder → one untitled section; each subfolder → a section. */
  private buildSections(courseFolder: FolderNode): Section[] {
    const sections: Section[] = [];

    const looseFiles = this.toRepositoryFiles(courseFolder.files, courseFolder.path);
    if (looseFiles.length > 0) {
      sections.push({ slug: "files", title: null, groups: [{ title: null, files: looseFiles }], fileCount: looseFiles.length });
    }

    for (const sectionFolder of courseFolder.sortedFolders()) {
      if (sectionFolder.name === STUDY_KIT_FOLDER) continue;
      const groups = this.buildGroups(sectionFolder);
      const fileCount = groups.reduce((total, group) => total + group.files.length, 0);
      if (fileCount === 0) continue;
      sections.push({ slug: toSlug(sectionFolder.name), title: toDisplayTitle(sectionFolder.name), groups, fileCount });
    }
    return sections;
  }

  /** Files in the section folder → one untitled group; each subfolder (flattened) → a group. */
  private buildGroups(sectionFolder: FolderNode): FileGroup[] {
    const groups: FileGroup[] = [];

    const looseFiles = this.toRepositoryFiles(sectionFolder.files, sectionFolder.path);
    if (looseFiles.length > 0) groups.push({ title: null, files: looseFiles });

    for (const groupFolder of sectionFolder.sortedFolders()) {
      const files = this.toRepositoryFiles(groupFolder.allFiles(), groupFolder.path);
      if (files.length > 0) groups.push({ title: toDisplayTitle(groupFolder.name), files });
    }
    return groups;
  }

  private toRepositoryFiles(entries: RepositoryTreeEntry[], relativeTo: string): RepositoryFile[] {
    return entries
      .filter(isRealFile)
      .map((entry) => this.toRepositoryFile(entry, relativeTo))
      .sort((first, second) => compareNaturally(first.displayName, second.displayName));
  }

  private toRepositoryFile(entry: RepositoryTreeEntry, relativeTo: string): RepositoryFile {
    const name = entry.path.slice(entry.path.lastIndexOf("/") + 1);
    return {
      name,
      displayName: entry.path.slice(relativeTo.length + 1),
      path: entry.path,
      extension: fileExtension(name),
      sizeBytes: entry.sizeBytes,
    };
  }
}
