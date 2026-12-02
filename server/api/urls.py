from django.urls import path

from api import views

urlpatterns = [
    path("health/", views.HealthCheckView.as_view(), name="health-check"),
    path("contact/", views.ContactSubmissionView.as_view(), name="contact-submission"),
]
