from django.urls import path, re_path

from apps.catalog import views

app_name = "catalog"

UNIVERSITY_PATH = "<slug:university_slug>/"
PROGRAMME_PATH = f"{UNIVERSITY_PATH}<slug:programme_slug>/"
COURSE_PATH = f"{PROGRAMME_PATH}semester-<int:semester>/<slug:course_slug>/"

# Mounted at /u/ in config/urls.py.
urlpatterns = [
    path("", views.UniversityIndexView.as_view(), name="universities"),
    path(UNIVERSITY_PATH, views.UniversityView.as_view(), name="university"),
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

# Old addresses, mounted at the site root: /semester-3/..., /specializations/...
# and /btech-cse/... all move under /u/upes/btech-cse/.
legacy_urlpatterns = [
    re_path(
        r"^(?P<legacy_path>(?:semester-\d+|specializations)/.*)$",
        views.LegacyPathRedirectView.as_view(),
    ),
    re_path(r"^btech-cse/(?P<legacy_path>.*)$", views.LegacyPathRedirectView.as_view()),
]
