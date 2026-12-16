"""
Renders every public page to an HTML file, for static hosting on Vercel.

The page list comes from the sitemaps, so a page in the sitemap is a page in the
build. Pages that need a server (contact, search) are left out: the host
forwards those paths to the Django server instead.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from django.conf import settings
from django.test import Client

from apps.catalog.selectors import mapped_courses
from apps.library.selectors import all_diagrams
from config.sitemaps import SITEMAPS

SERVER_RENDERED_PATH_PREFIXES = ("/contact/", "/search/")
EXTRA_FILE_PATHS = ("/robots.txt", "/sitemap.xml")
MISSING_PAGE_PATH = "/this-page-does-not-exist/"


class StaticSiteBuildError(Exception):
    pass


@dataclass(frozen=True)
class StaticSiteSummary:
    page_count: int
    output_directory: Path


class StaticSiteBuilder:
    def __init__(self, output_directory: Path, public_site_url: str):
        self.output_directory = output_directory
        public_url = urlsplit(public_site_url)
        self.client = Client(headers={"host": public_url.netloc})
        self.is_secure = public_url.scheme == "https"

    def build(self) -> StaticSiteSummary:
        if self.output_directory.exists():
            shutil.rmtree(self.output_directory)
        self.output_directory.mkdir(parents=True)

        page_paths = self.page_paths()
        for path in [*page_paths, *self.file_paths()]:
            self._write(path, self._fetch(path, expected_status=200))
        self._write("/404.html", self._fetch(MISSING_PAGE_PATH, expected_status=404))
        shutil.copytree(settings.STATIC_ROOT, self.output_directory / "static")
        return StaticSiteSummary(page_count=len(page_paths), output_directory=self.output_directory)

    def page_paths(self) -> list[str]:
        paths = []
        for sitemap_class in SITEMAPS.values():
            sitemap = sitemap_class()
            paths.extend(sitemap.location(item) for item in sitemap.items())
        paths.extend(f"{course.get_absolute_url()}print/" for course in mapped_courses())
        return [path for path in paths if not path.startswith(SERVER_RENDERED_PATH_PREFIXES)]

    @staticmethod
    def file_paths() -> list[str]:
        """Non-HTML files: robots.txt, the sitemap and every diagram's SVG."""
        return [*EXTRA_FILE_PATHS, *(diagram.get_absolute_url() for diagram in all_diagrams())]

    def _fetch(self, path: str, expected_status: int) -> bytes:
        response = self.client.get(path, secure=self.is_secure)
        if response.status_code != expected_status:
            raise StaticSiteBuildError(
                f"{path} returned {response.status_code}, expected {expected_status}"
            )
        return response.content

    def _write(self, path: str, content: bytes) -> None:
        relative_path = path.lstrip("/")
        if not relative_path or relative_path.endswith("/"):
            relative_path += "index.html"
        file_path = self.output_directory / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_bytes(content)
