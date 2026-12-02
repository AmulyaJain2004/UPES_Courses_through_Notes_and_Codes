from django.urls import path

from api import views

# URL paths are kept as-is so the deployed frontend keeps working while the
# backend and frontend are deployed independently (Render / Vercel).
urlpatterns = [
    path("health/", views.HealthCheckView.as_view(), name="health-check"),
    path(
        "github-contents/",
        views.RepositoryContentsView.as_view(),
        name="repository-contents",
    ),
    path("contact/", views.ContactSubmissionView.as_view(), name="contact-submission"),
]
