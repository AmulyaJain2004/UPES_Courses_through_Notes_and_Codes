/**
 * Turns repository folder and file names into readable titles and URL slugs.
 * Folder names stay as they are in the repository; only their display changes.
 */

/** Titles that the generic rules below can't produce nicely. */
const TITLE_OVERRIDES: Record<string, string> = {
  DataBase_Management_Systems_DBMS: "Database Management Systems",
  Object_Oriented_Programming_OOPS: "Object Oriented Programming (Java)",
  Operating_Systems_OS: "Operating Systems",
  Elements_of_AIML: "Elements of AI & ML",
  Linux_BashShell_Programming: "Linux & Bash Shell Programming",
  Devops: "DevOps",
  IOT: "IoT",
  Full_Stack: "Full Stack Development",
  Research_Methodology_CS: "Research Methodology",
  "Probability_Entropy_&_MC_Simulation": "Probability, Entropy & Monte Carlo Simulation",
  GATE_Exam: "GATE Exam",
  LateMinuteHacks: "Last-Minute Hacks",
  Rlang: "R Language",
  "ML-DL-Intensive_Training": "ML/DL Intensive Training",
  Class_codes: "Class Code",
  ClassCodes: "Class Code",
  forKnowledge: "Further Reading",
};

const LOWERCASE_JOINING_WORDS = new Set(["and", "of", "for", "to", "in", "with", "the"]);

/**
 * "Data_Structures_And_Algorithms" → "Data Structures and Algorithms"
 * "unit_2" / "Unit-2" / "Unit2"    → "Unit 2"
 * "CloudComputing_&_Virtualization" → "Cloud Computing & Virtualization"
 */
export function toDisplayTitle(folderName: string): string {
  const override = TITLE_OVERRIDES[folderName];
  if (override) return override;

  const words = folderName
    .replace(/[_-]+/g, " ")
    .replace(/([a-z])([A-Z])/g, "$1 $2")
    .replace(/([A-Za-z])(\d)/g, "$1 $2")
    .replace(/\s+/g, " ")
    .trim()
    .split(" ");

  return words
    .map((word, index) => {
      const lowerWord = word.toLowerCase();
      if (index > 0 && LOWERCASE_JOINING_WORDS.has(lowerWord)) return lowerWord;
      return word.charAt(0).toUpperCase() + word.slice(1);
    })
    .join(" ");
}

/** "CloudComputing_&_Virtualization" → "cloudcomputing-and-virtualization" */
export function toSlug(name: string): string {
  return name
    .toLowerCase()
    .replace(/&/g, " and ")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

export function fileExtension(fileName: string): string {
  const dotIndex = fileName.lastIndexOf(".");
  return dotIndex > 0 ? fileName.slice(dotIndex + 1).toLowerCase() : "";
}

const naturalCollator = new Intl.Collator("en", { numeric: true, sensitivity: "base" });

/** Sorts "Unit 2" before "Unit 10". */
export function compareNaturally(first: string, second: string): number {
  return naturalCollator.compare(first, second);
}
