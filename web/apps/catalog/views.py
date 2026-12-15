"""HTTP layer only: ask a selector for data, 404 when there is none, render."""

from django.http import Http404
from django.views.generic import TemplateView

from apps.catalog import selectors
from apps.core.caching import cached_page


@cached_page
class HomeView(TemplateView):
    template_name = "catalog/home.html"

    def get_context_data(self, **kwargs):
        summaries = selectors.semester_summaries()
        years = {}
        for summary in summaries:
            years.setdefault(summary.year, []).append(summary)
        return super().get_context_data(
            years=sorted(years.items()),
            specializations=selectors.all_specializations(),
            **kwargs,
        )


@cached_page
class SemesterView(TemplateView):
    template_name = "catalog/semester.html"

    def get_context_data(self, **kwargs):
        semester_courses = selectors.semester_courses(self.kwargs["semester"])
        if semester_courses is None:
            raise Http404("No such semester")
        return super().get_context_data(semester_courses=semester_courses, **kwargs)


@cached_page
class CourseView(TemplateView):
    template_name = "catalog/course.html"

    def get_context_data(self, **kwargs):
        course = selectors.course_with_units(self.kwargs["semester"], self.kwargs["course_slug"])
        if course is None:
            raise Http404("No such course")
        units = list(course.units.all())
        return super().get_context_data(
            course=course,
            units=units,
            has_notes=any(unit.has_note for unit in units),
            **kwargs,
        )


@cached_page
class UnitView(TemplateView):
    template_name = "catalog/unit.html"

    def get_context_data(self, **kwargs):
        unit = selectors.unit_with_note(
            self.kwargs["semester"], self.kwargs["course_slug"], self.kwargs["unit_number"]
        )
        if unit is None:
            raise Http404("No such unit")
        previous_unit, next_unit = selectors.sibling_units(unit)
        return super().get_context_data(
            unit=unit,
            course=unit.course,
            note=getattr(unit, "note", None),
            previous_unit=previous_unit,
            next_unit=next_unit,
            **kwargs,
        )


@cached_page
class CoursePrintView(TemplateView):
    """Every note of a course on one page, laid out for printing or saving as PDF."""

    template_name = "catalog/course_print.html"

    def get_context_data(self, **kwargs):
        course = selectors.course_with_notes(self.kwargs["semester"], self.kwargs["course_slug"])
        if course is None:
            raise Http404("No such course")
        noted_units = [unit for unit in course.units.all() if hasattr(unit, "note")]
        if not noted_units:
            raise Http404("This course has no notes yet")
        return super().get_context_data(course=course, noted_units=noted_units, **kwargs)


@cached_page
class SpecializationView(TemplateView):
    template_name = "catalog/specialization.html"

    def get_context_data(self, **kwargs):
        specialization, courses = selectors.specialization_with_courses(
            self.kwargs["specialization_slug"]
        )
        if specialization is None:
            raise Http404("No such specialization")
        semesters = {}
        for course in courses:
            semesters.setdefault(course.semester, []).append(course)
        return super().get_context_data(
            specialization=specialization, semesters=sorted(semesters.items()), **kwargs
        )
