"""
Browsing this repository's folders through the GitHub contents API.

`RepositoryPath` validates user input, `GitHubContentsClient` talks to GitHub,
and `RepositoryContentsService` adds caching on top. Each piece has a single
responsibility and can be tested (or replaced) on its own.
"""

from __future__ import annotations

import hashlib
import logging
from dataclasses import asdict, dataclass
from urllib.parse import quote

import requests
from django.conf import settings
from django.core.cache import BaseCache, cache

from api.exceptions import (
    InvalidRepositoryPathError,
    RepositoryPathNotFoundError,
    UpstreamRateLimitError,
    UpstreamUnavailableError,
)

logger = logging.getLogger(__name__)

MAX_PATH_LENGTH = 512
FORBIDDEN_SEGMENTS = {".", ".."}


@dataclass(frozen=True)
class RepositoryPath:
    """A validated, normalized path inside the repository ("" is the root).

    Validation matters for security: the path is placed into a GitHub API URL
    that is called with our token, so segments like ".." must never reach it.
    """

    value: str

    @classmethod
    def parse(cls, raw_path: str | None) -> RepositoryPath:
        candidate = (raw_path or "").strip().strip("/")
        if not candidate:
            return cls("")

        if len(candidate) > MAX_PATH_LENGTH:
            raise InvalidRepositoryPathError("Repository path is too long.")
        if "\\" in candidate or any(ord(character) < 32 for character in candidate):
            raise InvalidRepositoryPathError()

        segments = candidate.split("/")
        if any(not segment or segment in FORBIDDEN_SEGMENTS for segment in segments):
            raise InvalidRepositoryPathError()
        return cls("/".join(segments))

    def as_url_path(self) -> str:
        return "/".join(quote(segment, safe="") for segment in self.value.split("/"))

    @property
    def cache_key(self) -> str:
        digest = hashlib.sha256(self.value.encode("utf-8")).hexdigest()
        return f"repository_contents:{digest}"


@dataclass(frozen=True)
class RepositoryEntry:
    """The subset of a GitHub contents item that the frontend needs."""

    name: str
    path: str
    type: str
    size: int
    html_url: str
    download_url: str | None

    @classmethod
    def from_github_item(cls, item: dict) -> RepositoryEntry:
        return cls(
            name=item["name"],
            path=item["path"],
            type=item["type"],
            size=item.get("size", 0),
            html_url=item["html_url"],
            download_url=item.get("download_url"),
        )

    def to_dict(self) -> dict:
        return asdict(self)


class GitHubContentsClient:
    """Thin HTTP client for `GET /repos/{owner}/{repo}/contents/{path}`."""

    API_ROOT = "https://api.github.com"

    def __init__(
        self,
        repo_owner: str,
        repo_name: str,
        token: str = "",
        timeout_seconds: int = 10,
        http_session: requests.Session | None = None,
    ):
        self.repo_owner = repo_owner
        self.repo_name = repo_name
        self.token = token
        self.timeout_seconds = timeout_seconds
        self.http_session = http_session or requests.Session()

    def list_directory(self, repository_path: RepositoryPath) -> list[RepositoryEntry]:
        response = self._get_contents(repository_path, use_token=bool(self.token))

        if response.status_code == 401 and self.token:
            # The repository is public, so a revoked/expired token should
            # degrade to the anonymous rate limit instead of taking the site down.
            logger.error("GITHUB_TOKEN was rejected by GitHub (401); retrying without it.")
            response = self._get_contents(repository_path, use_token=False)

        self._raise_for_status(response)

        payload = response.json()
        if not isinstance(payload, list):
            raise InvalidRepositoryPathError("Repository path is not a folder.")
        return [RepositoryEntry.from_github_item(item) for item in payload]

    def _get_contents(self, repository_path: RepositoryPath, use_token: bool) -> requests.Response:
        try:
            return self.http_session.get(
                self._contents_url(repository_path),
                headers=self._headers(use_token),
                timeout=self.timeout_seconds,
            )
        except requests.RequestException as error:
            raise UpstreamUnavailableError() from error

    def _contents_url(self, repository_path: RepositoryPath) -> str:
        repo_url = f"{self.API_ROOT}/repos/{quote(self.repo_owner)}/{quote(self.repo_name)}"
        return f"{repo_url}/contents/{repository_path.as_url_path()}"

    def _headers(self, use_token: bool) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "UPES-Courses-Website",
        }
        if use_token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    @staticmethod
    def _raise_for_status(response: requests.Response) -> None:
        if response.ok:
            return
        if response.status_code == 404:
            raise RepositoryPathNotFoundError()
        if response.status_code in (403, 429):
            raise UpstreamRateLimitError()
        raise UpstreamUnavailableError()


class RepositoryContentsService:
    """Lists a repository folder, caching each folder listing."""

    def __init__(
        self,
        contents_client: GitHubContentsClient,
        response_cache: BaseCache,
        cache_seconds: int,
    ):
        self.contents_client = contents_client
        self.response_cache = response_cache
        self.cache_seconds = cache_seconds

    @classmethod
    def from_settings(cls) -> RepositoryContentsService:
        contents_client = GitHubContentsClient(
            repo_owner=settings.GITHUB_REPO_OWNER,
            repo_name=settings.GITHUB_REPO_NAME,
            token=settings.GITHUB_TOKEN,
            timeout_seconds=settings.GITHUB_REQUEST_TIMEOUT_SECONDS,
        )
        return cls(contents_client, cache, settings.GITHUB_CONTENTS_CACHE_SECONDS)

    def list_directory(self, raw_path: str | None) -> list[dict]:
        repository_path = RepositoryPath.parse(raw_path)

        cached_entries = self.response_cache.get(repository_path.cache_key)
        if cached_entries is not None:
            return cached_entries

        entries = [
            entry.to_dict() for entry in self.contents_client.list_directory(repository_path)
        ]
        self.response_cache.set(repository_path.cache_key, entries, self.cache_seconds)
        return entries
