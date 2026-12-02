import { describe, expect, it } from "vitest";

import { ContentIndexBuilder } from "./buildContentIndex";
import { ContentCatalog } from "./ContentCatalog";
import { ContentSearch } from "./ContentSearch";
import { compareNaturally, toDisplayTitle, toSlug } from "./naming";
import { RepositoryUrls } from "./repositoryUrls";
import { buildStudyPrompt, studyPromptFileName } from "./studyPrompt";
import type { RepositoryTreeEntry } from "./types";

const REAL = 500;
const PLACEHOLDER = 1;

const TREE: RepositoryTreeEntry[] = [
  { path: "README.md", sizeBytes: REAL },
  { path: "client/src/App.tsx", sizeBytes: REAL },
  { path: "2nd-year/Semester-4/Object_Oriented_Programming_OOPS/Notes/Unit1.pdf", sizeBytes: REAL },
  { path: "2nd-year/Semester-4/Object_Oriented_Programming_OOPS/Experiments/Experiment-10/B.java", sizeBytes: REAL },
  { path: "2nd-year/Semester-4/Object_Oriented_Programming_OOPS/Experiments/Experiment-2/A.java", sizeBytes: REAL },
  { path: "2nd-year/Semester-4/Object_Oriented_Programming_OOPS/Experiments/Experiment-2/util/Helper.java", sizeBytes: REAL },
  { path: "2nd-year/Semester-4/Object_Oriented_Programming_OOPS/Syllabus.pdf", sizeBytes: REAL },
  { path: "2nd-year/Semester-4/Linear_Algebra/notes.txt", sizeBytes: PLACEHOLDER },
  { path: "2nd-year/Semester-4-Specializations/Devops/unit_1/intro.pptx", sizeBytes: REAL },
  { path: "2nd-year/Semester-4-Specializations/Devops/unit_1/git.pptx", sizeBytes: REAL },
  { path: "2nd-year/Semester-3/Operating_Systems_OS/Unit1.md", sizeBytes: PLACEHOLDER },
  { path: "1st-year/Semester-1/C_Programming/Notes/Pointers.md", sizeBytes: REAL },
  { path: "1st-year/Semester-1/C_Programming/Notes/Arrays.md", sizeBytes: REAL },
  { path: "Important_Resources/Syllabus/btech-cse.pdf", sizeBytes: REAL },
  { path: "Important_Resources/Aptitude/notes.md", sizeBytes: PLACEHOLDER },
  { path: "ML-DL-Intensive_Training/Day-01/pipeline.ipynb", sizeBytes: REAL },
  { path: "2nd-year/Semester-4/Linear_Algebra/Study_Kit/notes.md", sizeBytes: REAL },
  { path: "2nd-year/Semester-4/Linear_Algebra/Study_Kit/links.md", sizeBytes: REAL },
  { path: "2nd-year/Semester-4/Linear_Algebra/Study_Kit/study-prompt.md", sizeBytes: PLACEHOLDER },
];

const contentIndex = new ContentIndexBuilder(new Date("2026-01-01T00:00:00Z")).build(TREE);
const catalog = new ContentCatalog(contentIndex);

describe("naming", () => {
  it("produces readable titles", () => {
    expect(toDisplayTitle("Data_Structures_And_Algorithms")).toBe("Data Structures and Algorithms");
    expect(toDisplayTitle("CloudComputing_&_Virtualization")).toBe("Cloud Computing & Virtualization");
    expect(toDisplayTitle("unit_2")).toBe("Unit 2");
    expect(toDisplayTitle("Unit2")).toBe("Unit 2");
    expect(toDisplayTitle("Object_Oriented_Programming_OOPS")).toBe("Object Oriented Programming (Java)");
  });

  it("produces URL-safe slugs", () => {
    expect(toSlug("CloudComputing_&_Virtualization")).toBe("cloudcomputing-and-virtualization");
    expect(toSlug("Semester-4-Specializations")).toBe("semester-4-specializations");
  });

  it("sorts numbers naturally", () => {
    expect(["Unit 10", "Unit 2", "Unit 1"].sort(compareNaturally)).toEqual(["Unit 1", "Unit 2", "Unit 10"]);
  });
});

describe("ContentIndexBuilder", () => {
  it("builds years and semesters in order and ignores non-content folders", () => {
    expect(contentIndex.years.map((year) => year.title)).toEqual(["1st year", "2nd year"]);
    const secondYear = contentIndex.years[1]!;
    expect(secondYear.semesters.map((semester) => semester.title)).toEqual([
      "Semester 3",
      "Semester 4",
      "Semester 4 · Specializations",
    ]);
  });

  it("gives each subject a route, breadcrumbs and semester", () => {
    const course = catalog.findCourse("/2nd-year/semester-4/object-oriented-programming-oops");
    expect(course?.title).toBe("Object Oriented Programming (Java)");
    expect(course?.semesterNumber).toBe(4);
    expect(course?.breadcrumbs.map((crumb) => crumb.label)).toEqual(["2nd year", "Semester 4"]);
  });

  it("groups files into sections and naturally ordered groups", () => {
    const course = catalog.findCourse("/2nd-year/semester-4/object-oriented-programming-oops")!;
    expect(course.sections.map((section) => section.title)).toEqual([null, "Experiments", "Notes"]);

    const experiments = course.sections[1]!;
    expect(experiments.groups.map((group) => group.title)).toEqual(["Experiment 2", "Experiment 10"]);
    expect(experiments.groups[0]!.files.map((file) => file.displayName)).toEqual(["A.java", "util/Helper.java"]);
    expect(course.fileCount).toBe(5);
  });

  it("hides placeholder files and flags subjects that need content", () => {
    const operatingSystems = catalog.findCourse("/2nd-year/semester-3/operating-systems-os")!;
    expect(operatingSystems.fileCount).toBe(0);
    expect(operatingSystems.sections).toEqual([]);
    expect(catalog.subjectsNeedingContent().map((course) => course.title)).toEqual(["Operating Systems"]);
  });

  it("reads the study kit separately from the archive", () => {
    const linearAlgebra = catalog.findCourse("/2nd-year/semester-4/linear-algebra")!;
    expect(linearAlgebra.studyKit.notes?.name).toBe("notes.md");
    expect(linearAlgebra.studyKit.links?.name).toBe("links.md");
    expect(linearAlgebra.studyKit.customPrompt).toBeNull();
    expect(linearAlgebra.sections).toEqual([]);
    expect(linearAlgebra.needsContent).toBe(false);
    expect(catalog.findFile("2nd-year/Semester-4/Linear_Algebra/Study_Kit/notes.md")?.course.title).toBe("Linear Algebra");
  });

  it("builds resource categories, training and the syllabus link", () => {
    expect(catalog.resources.map((course) => course.route)).toEqual(["/resources/aptitude", "/resources/syllabus"]);
    expect(catalog.training[0]?.title).toBe("ML/DL Intensive Training");
    expect(catalog.syllabusPath).toBe("Important_Resources/Syllabus/btech-cse.pdf");
  });
});

describe("ContentSearch", () => {
  const search = new ContentSearch(catalog.allCourses());

  it("matches every term, ranking courses before files", () => {
    const results = search.search("devops");
    expect(results[0]).toMatchObject({ kind: "course" });
    expect(results.filter((result) => result.kind === "file")).toHaveLength(2);
  });

  it("matches file names across separators", () => {
    const [firstResult] = search.search("helper java");
    expect(firstResult).toMatchObject({ kind: "file", file: { name: "Helper.java" } });
  });

  it("returns nothing for a blank query", () => {
    expect(search.search("   ")).toEqual([]);
  });
});

describe("study prompt", () => {
  const course = catalog.findCourse("/2nd-year/semester-4/object-oriented-programming-oops")!;

  it("names the subject and semester and has no em dashes", () => {
    const prompt = buildStudyPrompt(course);
    expect(prompt).toContain("**Object Oriented Programming (Java)**");
    expect(prompt).toContain("Semester: Semester 4");
    expect(prompt).not.toMatch(/\u2014|\u2013/);
  });

  it("gets a file name from the subject title", () => {
    expect(studyPromptFileName(course)).toBe("object-oriented-programming-java-study-prompt.md");
  });
});

describe("ContentCatalog.findFile", () => {
  it("finds archive files with their course", () => {
    const location = catalog.findFile("2nd-year/Semester-4/Object_Oriented_Programming_OOPS/Notes/Unit1.pdf");
    expect(location?.course.slug).toBe("object-oriented-programming-oops");
    expect(catalog.findFile("missing.pdf")).toBeUndefined();
  });
});

describe("RepositoryUrls", () => {
  const urls = new RepositoryUrls({ owner: "owner", name: "repo", branch: "main" });

  it("encodes each path segment", () => {
    expect(urls.view("Cloud & Co/Unit #1.pdf")).toBe(
      "https://github.com/owner/repo/blob/main/Cloud%20%26%20Co/Unit%20%231.pdf",
    );
    expect(urls.download("a/b.py")).toBe("https://raw.githubusercontent.com/owner/repo/main/a/b.py");
  });
});
