import smtplib
from unittest import mock

from anymail.exceptions import AnymailAPIError
from django.core import mail
from django.core.cache import cache
from django.test import SimpleTestCase, override_settings
from django.urls import reverse

from apps.contact.views import ContactView

VALID_SUBMISSION = {
    "name": "Test Student",
    "email": "student@example.com",
    "subject": "Missing DBMS notes",
    "message": "Could you add unit 3 notes?",
}


class ContactViewTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.contact_url = reverse("contact:form")

    def test_valid_submission_emails_only_the_owner_then_redirects(self):
        response = self.client.post(self.contact_url, VALID_SUBMISSION)

        self.assertRedirects(response, reverse("contact:sent"))
        self.assertEqual(len(mail.outbox), 1)
        sent_email = mail.outbox[0]
        self.assertEqual(sent_email.to, ["owner@example.com"])
        self.assertEqual(sent_email.reply_to, ["student@example.com"])
        self.assertIn("Missing DBMS notes", sent_email.subject)

    def test_invalid_submission_shows_field_errors(self):
        response = self.client.post(
            self.contact_url, {**VALID_SUBMISSION, "email": "not-an-email", "message": ""}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.context["form"].errors), {"email", "message"})
        self.assertEqual(mail.outbox, [])

    def test_multiline_subject_is_rejected(self):
        response = self.client.post(
            self.contact_url, {**VALID_SUBMISSION, "subject": "Hi\nBcc: victim@example.com"}
        )
        self.assertIn("subject", response.context["form"].errors)
        self.assertEqual(mail.outbox, [])

    def test_honeypot_submission_looks_successful_but_sends_nothing(self):
        response = self.client.post(
            self.contact_url, {**VALID_SUBMISSION, "website": "http://spam.example"}
        )
        self.assertRedirects(response, reverse("contact:sent"))
        self.assertEqual(mail.outbox, [])

    @override_settings(CONTACT_SUBMISSION_RATE="3/hour")
    def test_submissions_are_rate_limited(self):
        for _ in range(3):
            self.client.post(self.contact_url, VALID_SUBMISSION)

        response = self.client.post(self.contact_url, VALID_SUBMISSION)

        self.assertContains(response, "Too many messages", status_code=429)
        self.assertEqual(len(mail.outbox), 3)

    def test_smtp_failure_shows_an_error_without_details(self):
        with (
            mock.patch(
                "django.core.mail.EmailMessage.send",
                side_effect=smtplib.SMTPAuthenticationError(535, b"bad password"),
            ),
            self.assertLogs("apps.contact.services.contact_notifier", level="ERROR"),
        ):
            response = self.client.post(self.contact_url, VALID_SUBMISSION)

        self.assertContains(response, "could not be sent", status_code=503)
        self.assertNotIn("password", response.content.decode())

    def test_email_api_failure_shows_an_error_without_details(self):
        with (
            mock.patch(
                "django.core.mail.EmailMessage.send",
                side_effect=AnymailAPIError("Invalid API key re_secret123"),
            ),
            self.assertLogs("apps.contact.services.contact_notifier", level="ERROR"),
        ):
            response = self.client.post(self.contact_url, VALID_SUBMISSION)

        self.assertContains(response, "could not be sent", status_code=503)
        self.assertNotIn("re_secret123", response.content.decode())

    def test_unexpected_errors_render_the_generic_500_page(self):
        self.client.raise_request_exception = False
        with (
            mock.patch.object(
                ContactView,
                "contact_notifier_factory",
                side_effect=RuntimeError("database password is hunter2"),
            ),
            self.assertLogs("django.request", level="ERROR"),
        ):
            response = self.client.post(self.contact_url, VALID_SUBMISSION)

        self.assertEqual(response.status_code, 500)
        self.assertNotIn("hunter2", response.content.decode())
