/** The GitHub repository whose folders this site presents. */
export const REPOSITORY = {
  owner: "AmulyaJain2004",
  name: "UPES_Courses_through_Notes_and_Codes",
  branch: "main",
} as const;

export const REPOSITORY_URL = `https://github.com/${REPOSITORY.owner}/${REPOSITORY.name}`;
export const ISSUES_URL = `${REPOSITORY_URL}/issues`;
export const CONTRIBUTING_URL = `${REPOSITORY_URL}/blob/main/CONTRIBUTING.md`;
