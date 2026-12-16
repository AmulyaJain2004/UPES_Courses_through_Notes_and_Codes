"""HTTP layer only: ask a selector for data, 404 when there is none, render."""

from django.http import Http404, HttpResponsePermanentRedirect
from django.views import View
from django.views.generic import TemplateView

from apps.catalog import selectors
from apps.core.caching import cached_page
from apps.library.selectors import printable_concepts

# B.Tech CSE pages first lived at the top level (/semester-3/...), then under
# /btech-cse/. Both kinds of old address redirect to its home under /u/upes/.
LEGACY_UNIVERSITY_SLUG = "upes"
LEGACY_PROGRAMME_SLUG = "btech-cse"


@cached_page
class UniversityIndexView(TemplateView):
    template_name = "catalog/university_index.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            universities=selectors.universities_with_programmes(), **kwargs
        )


@cached_page
class UniversityView(TemplateView):
    template_name = "catalog/university.html"

    def get_context_data(self, **kwargs):
        university, overviews = selectors.university_overview(self.kwargs["university_slug"])
        if university is None:
            raise Http404("No such university")
        return super().get_context_data(university=university, overviews=overviews, **kwargs)


class ProgrammeLookupMixin:
    def programme_lookup(self) -> tuple[str, str]:
        return (self.kwargs["university_slug"], self.kwargs["programme_slug"])

    def course_lookup(self) -> tuple:
        return (*self.programme_lookup(), self.kwargs["semester"], self.kwargs["course_slug"])


@cached_page
class ProgrammeView(ProgrammeLookupMixin, TemplateView):
    template_name = "catalog/programme.html"

    def get_context_data(self, **kwargs):
        overview = selectors.programme_overview(*self.programme_lookup())
        if overview is None:
            raise Http404("No such programme")
        return super().get_context_data(
            overview=overview,
            programme=overview.programme,
            university=overview.programme.university,
            **kwargs,
        )


@cached_page
class SemesterView(ProgrammeLookupMixin, TemplateView):
    template_name = "catalog/semester.html"

    def get_context_data(self, **kwargs):
        semester_courses = selectors.semester_courses(
            *self.programme_lookup(), self.kwargs["semester"]
        )
        if semester_courses is None:
            raise Http404("No such semester")
        programme = semester_courses.programme
        return super().get_context_data(
            semester_courses=semester_courses,
            programme=programme,
            university=programme.university,
            **kwargs,
        )


@cached_page
class CourseView(ProgrammeLookupMixin, TemplateView):
    template_name = "catalog/course.html"

    def get_context_data(self, **kwargs):
        course, routes = selectors.course_with_routes(*self.course_lookup())
        if course is None:
            raise Http404("No such course")
        return super().get_context_data(
            course=course,
            programme=course.programme,
            university=course.programme.university,
            routes=routes,
            is_mapped=any(route.concepts for route in routes),
            **kwargs,
        )


@cached_page
class UnitView(ProgrammeLookupMixin, TemplateView):
    """A unit as an ordered route through canonical concept pages."""

    template_name = "catalog/unit.html"

    def get_context_data(self, **kwargs):
        route = selectors.unit_route(*self.course_lookup(), self.kwargs["unit_number"])
        if route is None:
            raise Http404("No such unit")
        unit = route.unit
        previous_unit, next_unit = selectors.sibling_units(unit)
        return super().get_context_data(
            unit=unit,
            concepts=route.concepts,
            course=unit.course,
            programme=unit.course.programme,
            university=unit.course.programme.university,
            previous_unit=previous_unit,
            next_unit=next_unit,
            **kwargs,
        )


@cached_page
class CoursePrintView(ProgrammeLookupMixin, TemplateView):
    """Every mapped concept of a course on one page, in unit order, for printing."""

    template_name = "catalog/course_print.html"

    def get_context_data(self, **kwargs):
        course, routes = selectors.course_with_routes(*self.course_lookup())
        if course is None:
            raise Http404("No such course")
        routes = [route for route in routes if route.concepts]
        if not routes:
            raise Http404("This course is not mapped to concepts yet")
        printable = printable_concepts(
            [concept.id for route in routes for concept in route.concepts]
        )
        units = [
            (route.unit, [(concept, *printable[concept.id]) for concept in route.concepts])
            for route in routes
        ]
        return super().get_context_data(
            course=course,
            programme=course.programme,
            university=course.programme.university,
            units=units,
            **kwargs,
        )


@cached_page
class SpecializationView(ProgrammeLookupMixin, TemplateView):
    template_name = "catalog/specialization.html"

    def get_context_data(self, **kwargs):
        specialization, courses = selectors.specialization_with_courses(
            *self.programme_lookup(), self.kwargs["specialization_slug"]
        )
        if specialization is None:
            raise Http404("No such specialization")
        semesters = {}
        for course in courses:
            semesters.setdefault(course.semester, []).append(course)
        programme = specialization.programme
        return super().get_context_data(
            specialization=specialization,
            programme=programme,
            university=programme.university,
            semesters=sorted(semesters.items()),
            **kwargs,
        )


class LegacyPathRedirectView(View):
    """Sends an old B.Tech CSE address to the same page under /u/upes/btech-cse/."""

    def get(self, request, legacy_path=""):
        return HttpResponsePermanentRedirect(
            f"/u/{LEGACY_UNIVERSITY_SLUG}/{LEGACY_PROGRAMME_SLUG}/{legacy_path}"
        )
