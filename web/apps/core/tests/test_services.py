from django.core.cache import cache
from django.test import RequestFactory, SimpleTestCase, override_settings

from apps.core.http import client_ip
from apps.core.services.rate_limiter import RateLimit, RateLimiter


class RateLimitParseTests(SimpleTestCase):
    def test_reads_count_and_period(self):
        self.assertEqual(RateLimit.parse("5/hour"), RateLimit(max_requests=5, window_seconds=3600))

    def test_rejects_malformed_rates(self):
        for rate in ("5", "five/hour", "5/fortnight", "/hour"):
            with self.subTest(rate=rate), self.assertRaises(ValueError):
                RateLimit.parse(rate)


class RateLimiterTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def test_allows_up_to_the_limit_then_blocks(self):
        limiter = RateLimiter(scope="test", rate=RateLimit.parse("2/minute"))
        self.assertEqual(
            [limiter.allow("1.2.3.4") for _ in range(3)],
            [True, True, False],
        )

    def test_counts_each_visitor_separately(self):
        limiter = RateLimiter(scope="test", rate=RateLimit.parse("1/minute"))
        self.assertTrue(limiter.allow("1.1.1.1"))
        self.assertTrue(limiter.allow("2.2.2.2"))


class ClientIpTests(SimpleTestCase):
    def setUp(self):
        self.request_factory = RequestFactory()

    @override_settings(NUM_PROXIES=1)
    def test_uses_the_address_added_by_the_trusted_proxy(self):
        request = self.request_factory.get(
            "/", HTTP_X_FORWARDED_FOR="6.6.6.6, 9.9.9.9", REMOTE_ADDR="10.0.0.1"
        )
        self.assertEqual(client_ip(request), "9.9.9.9")

    @override_settings(NUM_PROXIES=0)
    def test_ignores_forwarded_header_without_a_proxy(self):
        request = self.request_factory.get(
            "/", HTTP_X_FORWARDED_FOR="6.6.6.6", REMOTE_ADDR="10.0.0.1"
        )
        self.assertEqual(client_ip(request), "10.0.0.1")
