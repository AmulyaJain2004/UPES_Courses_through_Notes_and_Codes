import smtplib
from unittest import mock

from django.core import mail
from django.core.cache import cache
from django.test import SimpleTestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework.throttling import ScopedRateThrottle

from api.views import ContactSubmissionView

VALID_SUBMISSION = {
    "name": "Test Student",
    "email": "student@example.com",
    "subject": "Missing DBMS notes",
    "message": "Could you add unit 3 notes?",
}

REST_FRAMEWORK_TEST_SETTINGS = {
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "EXCEPTION_HANDLER": "api.exception_handler.api_exception_handler",
    "UNAUTHENTICATED_USER": None,
}


@override_settings(
    SECURE_SSL_REDIRECT=False,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    DEFAULT_FROM_EMAIL="site@example.com",
    CONTACT_NOTIFICATION_EMAIL="owner@example.com",
    REST_FRAMEWORK=REST_FRAMEWORK_TEST_SETTINGS,
)
class ContactSubmissionViewTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.api_client = APIClient()
        self.contact_submission_url = reverse("contact-submission")

    def test_valid_submission_emails_only_the_owner(self):
        response = self.api_client.post(
            self.contact_submission_url, VALID_SUBMISSION, format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        self.assertEqual(len(mail.outbox), 1)
        sent_email = mail.outbox[0]
        self.assertEqual(sent_email.to, ["owner@example.com"])
        self.assertEqual(sent_email.reply_to, ["student@example.com"])
        self.assertIn("Missing DBMS notes", sent_email.subject)

    def test_invalid_submission_returns_field_errors(self):
        invalid_submission = {**VALID_SUBMISSION, "email": "not-an-email", "message": ""}

        response = self.api_client.post(
            self.contact_submission_url, invalid_submission, format="json"
        )

        self.assertEqual(response.status_code, 400)
        response_body = response.json()
        self.assertIn("error", response_body)
        self.assertEqual(set(response_body["fields"]), {"email", "message"})
        self.assertEqual(mail.outbox, [])

    def test_multiline_subject_is_rejected(self):
        response = self.api_client.post(
            self.contact_submission_url,
            {**VALID_SUBMISSION, "subject": "Hi\nBcc: victim@example.com"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_honeypot_submission_looks_successful_but_sends_nothing(self):
        response = self.api_client.post(
            self.contact_submission_url,
            {**VALID_SUBMISSION, "website": "http://spam.example"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(mail.outbox, [])

    @mock.patch.dict(ScopedRateThrottle.THROTTLE_RATES, {"contact_submission": "3/hour"})
    def test_submissions_are_rate_limited(self):
        for _ in range(3):
            self.api_client.post(self.contact_submission_url, VALID_SUBMISSION, format="json")

        response = self.api_client.post(
            self.contact_submission_url, VALID_SUBMISSION, format="json"
        )

        self.assertEqual(response.status_code, 429)
        self.assertEqual(len(mail.outbox), 3)

    def test_smtp_failure_returns_503_without_details(self):
        with (
            mock.patch(
                "django.core.mail.EmailMessage.send",
                side_effect=smtplib.SMTPAuthenticationError(535, b"bad password"),
            ),
            self.assertLogs("api.services.contact_notifier", level="ERROR"),
        ):
            response = self.api_client.post(
                self.contact_submission_url, VALID_SUBMISSION, format="json"
            )

        self.assertEqual(response.status_code, 503)
        self.assertNotIn("password", response.content.decode())

    def test_unexpected_errors_do_not_leak_details(self):
        with (
            mock.patch.object(
                ContactSubmissionView,
                "contact_notifier_factory",
                side_effect=RuntimeError("database password is hunter2"),
            ),
            self.assertLogs("api.exception_handler", level="ERROR"),
        ):
            response = self.api_client.post(
                self.contact_submission_url, VALID_SUBMISSION, format="json"
            )

        self.assertEqual(response.status_code, 500)
        self.assertNotIn("hunter2", response.content.decode())


class HealthCheckViewTests(SimpleTestCase):
    def test_health_check_returns_ok(self):
        response = APIClient().get(reverse("health-check"))
        self.assertEqual(response.json(), {"status": "ok"})
