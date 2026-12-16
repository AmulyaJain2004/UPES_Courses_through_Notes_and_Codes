from django.urls import path, re_path

from apps.catalog import views

app_name = "catalog"

PROGRAMME_PATH = "<slug:programme_slug>/"
COURSE_PATH = f"{PROGRAMME_PATH}semester-<int:semester>/<slug:course_slug>/"

# Included last in config/urls.py: a programme slug sits at the top level, so
# every other top-level page must be matched first.
urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    re_path(
        r"^(?P<legacy_path>(?:semester-\d+|specializations)/.*)$",
        views.LegacyPathRedirectView.as_view(),
        name="legacy",
    ),
    path(PROGRAMME_PATH, views.ProgrammeView.as_view(), name="programme"),
    path(
        f"{PROGRAMME_PATH}semester-<int:semester>/",
        views.SemesterView.as_view(),
        name="semester",
    ),
    path(COURSE_PATH, views.CourseView.as_view(), name="course"),
    path(f"{COURSE_PATH}print/", views.CoursePrintView.as_view(), name="course_print"),
    path(f"{COURSE_PATH}unit-<int:unit_number>/", views.UnitView.as_view(), name="unit"),
    path(
        f"{PROGRAMME_PATH}specializations/<slug:specialization_slug>/",
        views.SpecializationView.as_view(),
        name="specialization",
    ),
]
