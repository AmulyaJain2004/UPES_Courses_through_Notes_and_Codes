"""Small helpers for reading facts about the incoming request."""

from django.conf import settings
from django.http import HttpRequest


def client_ip(request: HttpRequest) -> str:
    """
    The visitor's IP address.

    Behind NUM_PROXIES trusted proxies, the real client is that many entries from
    the right of X-Forwarded-For. Entries further left are set by the client and
    can't be trusted, so they are ignored.
    """
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR", "")
    forwarded_addresses = [address.strip() for address in forwarded_for.split(",") if address]
    if settings.NUM_PROXIES > 0 and forwarded_addresses:
        return forwarded_addresses[-min(settings.NUM_PROXIES, len(forwarded_addresses))]
    return request.META.get("REMOTE_ADDR", "")
