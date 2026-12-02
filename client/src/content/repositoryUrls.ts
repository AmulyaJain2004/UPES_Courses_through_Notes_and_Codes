import { REPOSITORY } from "../config/repository";

export interface RepositoryCoordinates {
  owner: string;
  name: string;
  branch: string;
}

/**
 * Builds GitHub URLs from repository paths. URLs are derived on demand rather
 * than stored in the content index, which keeps the shipped index small.
 */
export class RepositoryUrls {
  constructor(private readonly repository: RepositoryCoordinates) {}

  folder(path: string): string {
    return `${this.repositoryUrl()}/tree/${this.repository.branch}/${encodePath(path)}`;
  }

  view(path: string): string {
    return `${this.repositoryUrl()}/blob/${this.repository.branch}/${encodePath(path)}`;
  }

  download(path: string): string {
    const { owner, name, branch } = this.repository;
    return `https://raw.githubusercontent.com/${owner}/${name}/${branch}/${encodePath(path)}`;
  }

  private repositoryUrl(): string {
    return `https://github.com/${this.repository.owner}/${this.repository.name}`;
  }
}

function encodePath(path: string): string {
  return path.split("/").map(encodeURIComponent).join("/");
}

export const repositoryUrls = new RepositoryUrls(REPOSITORY);
