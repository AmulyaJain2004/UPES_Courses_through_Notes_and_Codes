from django.core.cache import cache
from django.test import SimpleTestCase, TestCase
from django.urls import reverse


class HealthCheckViewTests(SimpleTestCase):
    def test_returns_ok(self):
        response = self.client.get(reverse("core:health"))
        self.assertEqual(response.json(), {"status": "ok"})


class RobotsTxtViewTests(SimpleTestCase):
    def test_is_plain_text_and_points_to_the_sitemap(self):
        response = self.client.get(reverse("core:robots"))
        self.assertEqual(response["Content-Type"], "text/plain")
        self.assertContains(response, "Sitemap: http://testserver/sitemap.xml")
        self.assertContains(response, "Disallow: /admin/")


class SitemapTests(TestCase):
    def test_lists_the_static_pages(self):
        response = self.client.get(reverse("sitemap"))
        for url_name in ("pages:home", "library:subjects", "catalog:universities", "pages:about"):
            self.assertContains(response, f"http://testserver{reverse(url_name)}</loc>")


class ErrorPageTests(TestCase):
    def test_unknown_url_renders_the_404_page(self):
        response = self.client.get("/no-such-page/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Page not found", status_code=404)


class SecurityHeaderTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def test_pages_forbid_all_scripts_and_framing(self):
        response = self.client.get(reverse("pages:about"))
        policy = response["Content-Security-Policy"]
        self.assertIn("script-src 'none'", policy)
        self.assertIn("frame-ancestors 'none'", policy)
        self.assertEqual(response["X-Frame-Options"], "DENY")
