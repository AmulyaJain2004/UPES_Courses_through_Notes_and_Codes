"""
Single place that turns exceptions into API responses.

Every error response has the shape `{"error": "<human readable message>"}`,
plus `"fields"` for validation errors. Internal details are logged, never
returned to the client.
"""

import logging

from rest_framework import exceptions as drf_exceptions
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from api.exceptions import ApiServiceError

logger = logging.getLogger(__name__)

GENERIC_ERROR_MESSAGE = "Something went wrong. Please try again later."
VALIDATION_ERROR_MESSAGE = "Please correct the highlighted fields."


def api_exception_handler(exception, context):
    if isinstance(exception, ApiServiceError):
        logger.warning("%s: %s", type(exception).__name__, exception.public_message)
        return Response({"error": exception.public_message}, status=exception.status_code)

    response = drf_exception_handler(exception, context)
    if response is not None:
        return _normalize_drf_response(exception, response)

    logger.exception("Unhandled exception in %s", _view_name(context))
    return Response(
        {"error": GENERIC_ERROR_MESSAGE},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


def _normalize_drf_response(exception, response):
    if isinstance(exception, drf_exceptions.ValidationError):
        response.data = {"error": VALIDATION_ERROR_MESSAGE, "fields": response.data}
    elif isinstance(exception, drf_exceptions.Throttled):
        response.data = {"error": "Too many requests. Please try again later."}
    else:
        detail = response.data.get("detail") if isinstance(response.data, dict) else None
        response.data = {"error": str(detail or GENERIC_ERROR_MESSAGE)}
    return response


def _view_name(context):
    view = context.get("view")
    return type(view).__name__ if view is not None else "unknown view"
