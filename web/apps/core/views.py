from django.http import HttpRequest, JsonResponse
from django.views import View
from django.views.generic import TemplateView


class HealthCheckView(View):
    """Liveness probe for the host. Touches nothing, so it stays fast."""

    def get(self, request: HttpRequest) -> JsonResponse:
        return JsonResponse({"status": "ok"})


class RobotsTxtView(TemplateView):
    template_name = "core/robots.txt"
    content_type = "text/plain"
