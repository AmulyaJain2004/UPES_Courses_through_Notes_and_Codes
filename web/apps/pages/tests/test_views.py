from django.core.cache import cache
from django.test import SimpleTestCase
from django.urls import reverse

# Performance budget for pages without content: no database work, small HTML.
MAX_PAGE_BYTES = 8 * 1024


class StaticPageTests(SimpleTestCase):
    url_names = ("pages:home", "pages:about", "contact:form")

    def setUp(self):
        cache.clear()

    def test_pages_render(self):
        for url_name in self.url_names:
            with self.subTest(url_name=url_name):
                self.assertEqual(self.client.get(reverse(url_name)).status_code, 200)

    def test_pages_stay_within_budget_and_ship_no_javascript(self):
        # SimpleTestCase fails any test that queries the database.
        for url_name in self.url_names:
            with self.subTest(url_name=url_name):
                html = self.client.get(reverse(url_name)).content
                self.assertLess(len(html), MAX_PAGE_BYTES)
                self.assertNotIn(b"<script", html)

    def test_repeat_visit_gets_not_modified(self):
        first_response = self.client.get(reverse("pages:about"))
        repeat_response = self.client.get(
            reverse("pages:about"), HTTP_IF_NONE_MATCH=first_response["ETag"]
        )
        self.assertEqual(repeat_response.status_code, 304)
