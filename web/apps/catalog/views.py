"""HTTP layer only: ask a selector for data, 404 when there is none, render."""

from django.http import Http404, HttpResponsePermanentRedirect
from django.views import View
from django.views.generic import TemplateView

from apps.catalog import selectors
from apps.core.caching import cached_page

# Before programmes existed, B.Tech CSE pages lived at the top level
# (/semester-3/...). Those addresses now redirect here.
LEGACY_PROGRAMME_SLUG = "btech-cse"


@cached_page
class HomeView(TemplateView):
    template_name = "catalog/home.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(overviews=selectors.programme_overviews(), **kwargs)


@cached_page
class ProgrammeView(TemplateView):
    template_name = "catalog/programme.html"

    def get_context_data(self, **kwargs):
        overview = selectors.programme_overview(self.kwargs["programme_slug"])
        if overview is None:
            raise Http404("No such programme")
        return super().get_context_data(overview=overview, programme=overview.programme, **kwargs)


@cached_page
class SemesterView(TemplateView):
    template_name = "catalog/semester.html"

    def get_context_data(self, **kwargs):
        semester_courses = selectors.semester_courses(
            self.kwargs["programme_slug"], self.kwargs["semester"]
        )
        if semester_courses is None:
            raise Http404("No such semester")
        return super().get_context_data(
            semester_courses=semester_courses, programme=semester_courses.programme, **kwargs
        )


class CourseLookupMixin:
    def course_lookup(self):
        return (self.kwargs["programme_slug"], self.kwargs["semester"], self.kwargs["course_slug"])


@cached_page
class CourseView(CourseLookupMixin, TemplateView):
    template_name = "catalog/course.html"

    def get_context_data(self, **kwargs):
        course = selectors.course_with_units(*self.course_lookup())
        if course is None:
            raise Http404("No such course")
        units = list(course.units.all())
        return super().get_context_data(
            course=course,
            programme=course.programme,
            units=units,
            has_notes=any(unit.has_note for unit in units),
            **kwargs,
        )


@cached_page
class UnitView(CourseLookupMixin, TemplateView):
    template_name = "catalog/unit.html"

    def get_context_data(self, **kwargs):
        unit = selectors.unit_with_note(*self.course_lookup(), self.kwargs["unit_number"])
        if unit is None:
            raise Http404("No such unit")
        previous_unit, next_unit = selectors.sibling_units(unit)
        return super().get_context_data(
            unit=unit,
            course=unit.course,
            programme=unit.course.programme,
            note=getattr(unit, "note", None),
            previous_unit=previous_unit,
            next_unit=next_unit,
            **kwargs,
        )


@cached_page
class CoursePrintView(CourseLookupMixin, TemplateView):
    """Every note of a course on one page, laid out for printing or saving as PDF."""

    template_name = "catalog/course_print.html"

    def get_context_data(self, **kwargs):
        course = selectors.course_with_notes(*self.course_lookup())
        if course is None:
            raise Http404("No such course")
        noted_units = [unit for unit in course.units.all() if hasattr(unit, "note")]
        if not noted_units:
            raise Http404("This course has no notes yet")
        return super().get_context_data(
            course=course, programme=course.programme, noted_units=noted_units, **kwargs
        )


@cached_page
class SpecializationView(TemplateView):
    template_name = "catalog/specialization.html"

    def get_context_data(self, **kwargs):
        specialization, courses = selectors.specialization_with_courses(
            self.kwargs["programme_slug"], self.kwargs["specialization_slug"]
        )
        if specialization is None:
            raise Http404("No such specialization")
        semesters = {}
        for course in courses:
            semesters.setdefault(course.semester, []).append(course)
        return super().get_context_data(
            specialization=specialization,
            programme=specialization.programme,
            semesters=sorted(semesters.items()),
            **kwargs,
        )


class LegacyPathRedirectView(View):
    """Sends an old top-level B.Tech CSE address to the same page under its programme."""

    def get(self, request, legacy_path):
        return HttpResponsePermanentRedirect(f"/{LEGACY_PROGRAMME_SLUG}/{legacy_path}")
