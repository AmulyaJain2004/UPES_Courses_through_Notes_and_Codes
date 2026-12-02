"""
HTTP layer only: parse the request, call a service, shape the response.
Errors are raised as exceptions and rendered by `api.exception_handler`.
"""

import logging

from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from api.serializers import ContactSubmissionSerializer
from api.services.contact_notifier import ContactNotifier
from api.services.repository_contents import RepositoryContentsService

logger = logging.getLogger(__name__)

CONTACT_SUCCESS_MESSAGE = "Your message has been sent successfully! We'll get back to you soon."


class HealthCheckView(APIView):
    """Liveness probe for Render's health check."""

    def get(self, request):
        return Response({"status": "ok"})


class RepositoryContentsView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "repository_contents"
    repository_contents_service_factory = staticmethod(RepositoryContentsService.from_settings)

    def get(self, request):
        repository_contents_service = self.repository_contents_service_factory()
        entries = repository_contents_service.list_directory(request.query_params.get("dir_path"))
        return Response(entries)


class ContactSubmissionView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "contact_submission"
    contact_notifier_factory = staticmethod(ContactNotifier.from_settings)

    def post(self, request):
        serializer = ContactSubmissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if serializer.is_likely_spam:
            logger.info("Dropped contact submission that filled the honeypot field")
        else:
            self.contact_notifier_factory().notify(serializer.to_submission())

        # Same response either way, so bots can't tell they were filtered out.
        return Response({"success": True, "message": CONTACT_SUCCESS_MESSAGE})
