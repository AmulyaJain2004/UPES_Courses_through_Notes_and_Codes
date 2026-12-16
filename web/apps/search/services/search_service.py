"""
Keyword search over courses, units and notes.

Every word in the query must appear (case-insensitive). Results are grouped:
courses first, then units, then notes. Three queries per search. This is
enough for a catalog of this size; full-text and vector search come with RAG.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import reduce
from operator import and_

from django.db.models import Q

from apps.catalog.models import Course, Unit
from apps.notes.models import Note

MAX_QUERY_LENGTH = 100
MAX_QUERY_TERMS = 6
MAX_RESULTS_PER_KIND = 20
EXCERPT_RADIUS = 80


@dataclass(frozen=True)
class SearchResult:
    kind: str
    title: str
    url: str
    context: str


class SearchService:
    def search(self, query: str) -> list[SearchResult]:
        terms = self.terms_of(query)
        if not terms:
            return []
        return [*self._courses(terms), *self._units(terms), *self._notes(terms)]

    @staticmethod
    def terms_of(query: str) -> list[str]:
        return query[:MAX_QUERY_LENGTH].split()[:MAX_QUERY_TERMS]

    @staticmethod
    def _all_terms(terms, *fields):
        return reduce(
            and_,
            (
                reduce(lambda a, b: a | b, (Q(**{f"{f}__icontains": t}) for f in fields))
                for t in terms
            ),
        )

    def _courses(self, terms):
        courses = Course.objects.select_related("programme").filter(
            self._all_terms(terms, "name", "code")
        )
        return [
            SearchResult(
                kind="Course",
                title=f"{course.code} {course.name}",
                url=course.get_absolute_url(),
                context=f"{course.programme.short_name}, semester {course.semester}",
            )
            for course in courses[:MAX_RESULTS_PER_KIND]
        ]

    def _units(self, terms):
        units = Unit.objects.select_related("course__programme").filter(
            self._all_terms(terms, "title")
        )
        return [
            SearchResult(
                kind="Unit",
                title=f"Unit {unit.number}: {unit.title}",
                url=unit.get_absolute_url(),
                context=(
                    f"{unit.course.name}, {unit.course.programme.short_name} "
                    f"semester {unit.course.semester}"
                ),
            )
            for unit in units[:MAX_RESULTS_PER_KIND]
        ]

    def _notes(self, terms):
        notes = Note.objects.select_related("unit__course__programme").filter(
            self._all_terms(terms, "title", "plain_text")
        )
        return [
            SearchResult(
                kind="Notes",
                title=note.title,
                url=note.unit.get_absolute_url(),
                context=self._excerpt(note.plain_text, terms[0]),
            )
            for note in notes[:MAX_RESULTS_PER_KIND]
        ]

    @staticmethod
    def _excerpt(text: str, term: str) -> str:
        position = text.lower().find(term.lower())
        if position < 0:
            return text[: EXCERPT_RADIUS * 2]
        start = max(position - EXCERPT_RADIUS, 0)
        excerpt = " ".join(text[start : position + EXCERPT_RADIUS].split())
        return f"...{excerpt}..." if start else f"{excerpt}..."
