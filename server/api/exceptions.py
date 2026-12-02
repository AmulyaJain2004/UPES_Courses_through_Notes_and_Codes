"""
Domain exceptions raised by the service layer.

Services never import DRF or build HTTP responses; they raise these instead and
`api.exception_handler` translates each one into a consistent JSON response.
"""

from rest_framework import status


class ApiServiceError(Exception):
    """Base class for every expected, client-facing service failure."""

    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    public_message = "Something went wrong. Please try again later."

    def __init__(self, public_message: str | None = None):
        if public_message:
            self.public_message = public_message
        super().__init__(self.public_message)


class EmailDeliveryError(ApiServiceError):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    public_message = "Your message could not be sent right now. Please try again later."
