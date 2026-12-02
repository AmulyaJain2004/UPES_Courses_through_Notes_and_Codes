from unittest import mock

import requests
from django.core.cache import cache
from django.test import SimpleTestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from api.exceptions import (
    InvalidRepositoryPathError,
    RepositoryPathNotFoundError,
    UpstreamRateLimitError,
    UpstreamUnavailableError,
)
from api.services.repository_contents import (
    GitHubContentsClient,
    RepositoryContentsService,
    RepositoryEntry,
    RepositoryPath,
)
from api.views import RepositoryContentsView

GITHUB_ITEM = {
    "name": "Notes.md",
    "path": "2nd-year/Notes.md",
    "type": "file",
    "size": 42,
    "html_url": "https://github.com/owner/repo/blob/main/2nd-year/Notes.md",
    "download_url": "https://raw.githubusercontent.com/owner/repo/main/2nd-year/Notes.md",
    "sha": "ignored",
}


def build_http_response(status_code, payload=None):
    http_response = mock.Mock(spec=requests.Response)
    http_response.status_code = status_code
    http_response.ok = 200 <= status_code < 300
    http_response.json.return_value = payload
    return http_response


class RepositoryPathTests(SimpleTestCase):
    def test_empty_and_slash_only_paths_resolve_to_root(self):
        for raw_path in (None, "", "   ", "/"):
            self.assertEqual(RepositoryPath.parse(raw_path).value, "")

    def test_surrounding_slashes_are_stripped(self):
        self.assertEqual(RepositoryPath.parse("/2nd-year/Semester-3/").value, "2nd-year/Semester-3")

    def test_traversal_and_malformed_paths_are_rejected(self):
        malicious_paths = ["..", "../../user", "a/../../b", "a/./b", "a//b", "a\\b", "a\nb"]
        for raw_path in malicious_paths:
            with self.subTest(raw_path=raw_path), self.assertRaises(InvalidRepositoryPathError):
                RepositoryPath.parse(raw_path)

    def test_url_path_encodes_each_segment(self):
        repository_path = RepositoryPath.parse("Cloud Computing & Virtualization/Unit #1")
        self.assertEqual(
            repository_path.as_url_path(), "Cloud%20Computing%20%26%20Virtualization/Unit%20%231"
        )


class GitHubContentsClientTests(SimpleTestCase):
    def setUp(self):
        self.http_session = mock.Mock(spec=requests.Session)
        self.contents_client = GitHubContentsClient(
            "owner", "repo", token="secret", http_session=self.http_session
        )

    def test_lists_directory_and_sends_token(self):
        self.http_session.get.return_value = build_http_response(200, [GITHUB_ITEM])

        entries = self.contents_client.list_directory(RepositoryPath.parse("2nd-year"))

        self.assertEqual(entries, [RepositoryEntry.from_github_item(GITHUB_ITEM)])
        called_url = self.http_session.get.call_args.args[0]
        called_headers = self.http_session.get.call_args.kwargs["headers"]
        self.assertEqual(called_url, "https://api.github.com/repos/owner/repo/contents/2nd-year")
        self.assertEqual(called_headers["Authorization"], "Bearer secret")

    def test_maps_upstream_status_codes_to_domain_errors(self):
        expected_errors = {
            404: RepositoryPathNotFoundError,
            403: UpstreamRateLimitError,
            429: UpstreamRateLimitError,
            500: UpstreamUnavailableError,
        }
        for status_code, expected_error in expected_errors.items():
            self.http_session.get.return_value = build_http_response(status_code)
            with self.subTest(status_code=status_code), self.assertRaises(expected_error):
                self.contents_client.list_directory(RepositoryPath.parse(""))

    def test_network_failure_becomes_upstream_unavailable(self):
        self.http_session.get.side_effect = requests.Timeout()
        with self.assertRaises(UpstreamUnavailableError):
            self.contents_client.list_directory(RepositoryPath.parse(""))

    def test_file_path_is_rejected_as_not_a_folder(self):
        self.http_session.get.return_value = build_http_response(200, GITHUB_ITEM)
        with self.assertRaises(InvalidRepositoryPathError):
            self.contents_client.list_directory(RepositoryPath.parse("2nd-year/Notes.md"))

    def test_rejected_token_falls_back_to_anonymous_request(self):
        self.http_session.get.side_effect = [
            build_http_response(401),
            build_http_response(200, [GITHUB_ITEM]),
        ]

        with self.assertLogs("api.services.repository_contents", level="ERROR"):
            entries = self.contents_client.list_directory(RepositoryPath.parse(""))

        self.assertEqual(len(entries), 1)
        retry_headers = self.http_session.get.call_args_list[1].kwargs["headers"]
        self.assertNotIn("Authorization", retry_headers)


class RepositoryContentsServiceTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.contents_client = mock.Mock(spec=GitHubContentsClient)
        self.contents_client.list_directory.return_value = [
            RepositoryEntry.from_github_item(GITHUB_ITEM)
        ]
        self.repository_contents_service = RepositoryContentsService(
            self.contents_client, cache, cache_seconds=60
        )

    def test_second_call_is_served_from_cache(self):
        first_entries = self.repository_contents_service.list_directory("2nd-year")
        second_entries = self.repository_contents_service.list_directory("/2nd-year/")

        self.assertEqual(first_entries, second_entries)
        self.assertEqual(first_entries[0]["name"], "Notes.md")
        self.assertNotIn("sha", first_entries[0])
        self.contents_client.list_directory.assert_called_once()


@override_settings(
    SECURE_SSL_REDIRECT=False,
    REST_FRAMEWORK={
        "DEFAULT_AUTHENTICATION_CLASSES": [],
        "EXCEPTION_HANDLER": "api.exception_handler.api_exception_handler",
        "UNAUTHENTICATED_USER": None,
    },
)
class RepositoryContentsViewTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.api_client = APIClient()
        self.repository_contents_url = reverse("repository-contents")

    def test_returns_entries_from_service(self):
        repository_contents_service = mock.Mock(spec=RepositoryContentsService)
        repository_contents_service.list_directory.return_value = [{"name": "1st-year"}]

        with mock.patch.object(
            RepositoryContentsView,
            "repository_contents_service_factory",
            return_value=repository_contents_service,
        ):
            response = self.api_client.get(self.repository_contents_url, {"dir_path": "x"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [{"name": "1st-year"}])
        repository_contents_service.list_directory.assert_called_once_with("x")

    def test_invalid_path_returns_400_with_error_message(self):
        response = self.api_client.get(self.repository_contents_url, {"dir_path": "../../user"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"error": "Invalid repository path."})

    def test_unexpected_errors_do_not_leak_details(self):
        with (
            mock.patch.object(
                RepositoryContentsView,
                "repository_contents_service_factory",
                side_effect=RuntimeError("database password is hunter2"),
            ),
            self.assertLogs("api.exception_handler", level="ERROR"),
        ):
            response = self.api_client.get(self.repository_contents_url)

        self.assertEqual(response.status_code, 500)
        self.assertNotIn("hunter2", response.content.decode())
