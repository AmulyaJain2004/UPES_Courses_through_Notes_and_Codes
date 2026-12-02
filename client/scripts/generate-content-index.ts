/**
 * Generates src/generated/content-index.json from the repository tree.
 * Runs automatically before `npm run dev` and `npm run build`.
 *
 * Tree sources, in order of preference:
 *   1. GitCliTreeSource    — the local checkout (`git ls-files` + file sizes); no network.
 *   2. GitHubApiTreeSource — one call to GitHub's recursive tree API; used where the
 *                            build has no .git folder (Vercel). Set GITHUB_TOKEN to
 *                            avoid the shared anonymous rate limit.
 * Force one with CONTENT_SOURCE=git|github.
 */
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, statSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

import { REPOSITORY } from "../src/config/repository.ts";
import { ContentIndexBuilder } from "../src/content/buildContentIndex.ts";
import type { RepositoryTreeEntry } from "../src/content/types.ts";

const CLIENT_DIRECTORY = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const REPOSITORY_ROOT = resolve(CLIENT_DIRECTORY, "..");
const OUTPUT_PATH = resolve(CLIENT_DIRECTORY, "src/generated/content-index.json");

interface RepositoryTreeSource {
  readonly description: string;
  isAvailable(): boolean;
  listFiles(): Promise<RepositoryTreeEntry[]>;
}

class GitCliTreeSource implements RepositoryTreeSource {
  readonly description = "local git checkout";

  constructor(private readonly repositoryRoot: string) {}

  isAvailable(): boolean {
    if (!existsSync(resolve(this.repositoryRoot, ".git"))) return false;
    try {
      this.git(["rev-parse", "--is-inside-work-tree"]);
      return true;
    } catch {
      return false;
    }
  }

  async listFiles(): Promise<RepositoryTreeEntry[]> {
    // Tracked files as they are on disk, so new (staged) notes show up in local dev.
    const trackedPaths = this.git(["ls-files", "-z", "--cached"]).split("\0").filter(Boolean);
    return trackedPaths.flatMap((path) => {
      const absolutePath = resolve(this.repositoryRoot, path);
      if (!existsSync(absolutePath)) return []; // deleted but not yet staged
      return [{ path, sizeBytes: statSync(absolutePath).size }];
    });
  }

  private git(args: string[]): string {
    return execFileSync("git", args, { cwd: this.repositoryRoot, encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
  }
}

interface GitHubTreeResponse {
  truncated: boolean;
  tree: { path: string; type: string; size?: number }[];
}

class GitHubApiTreeSource implements RepositoryTreeSource {
  readonly description = "GitHub tree API";

  constructor(private readonly token: string | undefined) {}

  isAvailable(): boolean {
    return true;
  }

  async listFiles(): Promise<RepositoryTreeEntry[]> {
    const { owner, name, branch } = REPOSITORY;
    const url = `https://api.github.com/repos/${owner}/${name}/git/trees/${branch}?recursive=1`;
    const response = await fetch(url, { headers: this.headers() });
    if (!response.ok) {
      throw new Error(`GitHub tree API returned ${response.status} ${response.statusText}`);
    }

    const body = (await response.json()) as GitHubTreeResponse;
    if (body.truncated) throw new Error("GitHub tree API response was truncated");
    return body.tree
      .filter((item) => item.type === "blob")
      .map((item) => ({ path: item.path, sizeBytes: item.size ?? 0 }));
  }

  private headers(): Record<string, string> {
    const headers: Record<string, string> = {
      Accept: "application/vnd.github+json",
      "User-Agent": "upes-notes-content-index",
    };
    if (this.token) headers.Authorization = `Bearer ${this.token}`;
    return headers;
  }
}

function selectTreeSource(): RepositoryTreeSource {
  const gitSource = new GitCliTreeSource(REPOSITORY_ROOT);
  const githubSource = new GitHubApiTreeSource(process.env.GITHUB_TOKEN);
  const requestedSource = process.env.CONTENT_SOURCE;

  if (requestedSource === "github") return githubSource;
  if (requestedSource === "git") return gitSource;
  return gitSource.isAvailable() ? gitSource : githubSource;
}

async function generateContentIndex(): Promise<void> {
  const treeSource = selectTreeSource();
  const entries = await treeSource.listFiles();
  const contentIndex = new ContentIndexBuilder().build(entries);

  mkdirSync(dirname(OUTPUT_PATH), { recursive: true });
  writeFileSync(OUTPUT_PATH, `${JSON.stringify(contentIndex)}\n`);

  const courseCount =
    contentIndex.years.flatMap((year) => year.semesters.flatMap((semester) => semester.courses)).length +
    contentIndex.resources.length +
    contentIndex.training.length;
  console.log(`Content index: ${courseCount} pages from ${entries.length} files (${treeSource.description})`);
}

generateContentIndex().catch((error: unknown) => {
  const canReusePreviousIndex = existsSync(OUTPUT_PATH) && !process.env.CI;
  console.error(`Could not generate the content index: ${String(error)}`);
  if (canReusePreviousIndex) {
    console.warn("Reusing the previously generated index (local development only).");
    return;
  }
  process.exitCode = 1;
});
