"""
Delivering contact-form submissions to the site owner.

Only the owner is emailed. Submitters get no automatic confirmation, because the
form would otherwise let anyone send mail from our address to any inbox they
choose. Reply-To is the submitter, so the owner can simply reply.
"""

from __future__ import annotations

import logging
import smtplib
from dataclasses import dataclass

from anymail.exceptions import AnymailError
from django.conf import settings
from django.core.mail import EmailMessage

from apps.contact.exceptions import ContactDeliveryError

logger = logging.getLogger(__name__)

SUBJECT_PREFIX = "UPES Courses Contact"


@dataclass(frozen=True)
class ContactSubmission:
    name: str
    email: str
    subject: str
    message: str


class ContactNotifier:
    def __init__(self, sender_email: str, recipient_email: str):
        self.sender_email = sender_email
        self.recipient_email = recipient_email

    @classmethod
    def from_settings(cls) -> ContactNotifier:
        return cls(
            sender_email=settings.DEFAULT_FROM_EMAIL,
            recipient_email=settings.CONTACT_NOTIFICATION_EMAIL,
        )

    def notify(self, submission: ContactSubmission) -> None:
        email_message = EmailMessage(
            subject=f"{SUBJECT_PREFIX}: {submission.subject}",
            body=self._compose_body(submission),
            from_email=self.sender_email,
            to=[self.recipient_email],
            reply_to=[submission.email],
        )
        try:
            email_message.send(fail_silently=False)
        except (smtplib.SMTPException, OSError, AnymailError) as error:
            logger.exception("Failed to deliver contact submission")
            raise ContactDeliveryError() from error

    @staticmethod
    def _compose_body(submission: ContactSubmission) -> str:
        return (
            "New contact form submission\n\n"
            f"Name: {submission.name}\n"
            f"Email: {submission.email}\n"
            f"Subject: {submission.subject}\n\n"
            f"Message:\n{submission.message}\n\n"
            "---\n"
            "Sent from the UPES Courses through Notes and Codes contact form."
        )
