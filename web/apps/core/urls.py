from django.conf import settings
from django.urls import path

from apps.core import views

app_name = "core"

urlpatterns = [
    path("health/", views.HealthCheckView.as_view(), name="health"),
    path(
        "robots.txt",
        views.RobotsTxtView.as_view(extra_context={"admin_url_path": settings.ADMIN_URL_PATH}),
        name="robots",
    ),
]
