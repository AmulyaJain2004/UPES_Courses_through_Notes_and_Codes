"""Failures the contact service raises. Views turn them into pages."""


class ContactDeliveryError(Exception):
    """The message could not be emailed to the site owner."""

    public_message = "Your message could not be sent right now. Please try again later."
