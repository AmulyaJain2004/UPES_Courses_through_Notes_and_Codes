from django.urls import path

from apps.catalog import views

app_name = "catalog"

COURSE_PATH = "semester-<int:semester>/<slug:course_slug>/"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("semester-<int:semester>/", views.SemesterView.as_view(), name="semester"),
    path(COURSE_PATH, views.CourseView.as_view(), name="course"),
    path(f"{COURSE_PATH}print/", views.CoursePrintView.as_view(), name="course_print"),
    path(f"{COURSE_PATH}unit-<int:unit_number>/", views.UnitView.as_view(), name="unit"),
    path(
        "specializations/<slug:specialization_slug>/",
        views.SpecializationView.as_view(),
        name="specialization",
    ),
]
