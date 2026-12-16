"""
Deterministic keyword search over concepts, concept sections, courses and units.

Every word in the query must appear (case-insensitive). Results are grouped:
concepts first (title, aliases, subject), then sections of concepts (heading
and text, linking straight to the block's anchor), then courses and units.
Four queries per search. Retrieval for a future Ask feature is separate and
starts from the same blocks.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import reduce
from operator import and_, or_

from django.db.models import Q

from apps.catalog.models import Course, Unit
from apps.library.models import Concept, ConceptBlock

MAX_QUERY_LENGTH = 100
MAX_QUERY_TERMS = 6
MAX_RESULTS_PER_KIND = 20
EXCERPT_RADIUS = 80
COURSE_JOIN = "programme__university"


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
        return [
            *self._concepts(terms),
            *self._sections(terms),
            *self._courses(terms),
            *self._units(terms),
        ]

    @staticmethod
    def terms_of(query: str) -> list[str]:
        return query[:MAX_QUERY_LENGTH].split()[:MAX_QUERY_TERMS]

    @staticmethod
    def _all_terms(terms, *fields):
        """Every term matches at least one of the fields."""
        return reduce(
            and_,
            (
                reduce(or_, (Q(**{f"{field}__icontains": term}) for field in fields))
                for term in terms
            ),
        )

    def _concepts(self, terms):
        concepts = (
            Concept.objects.select_related("subject")
            .filter(self._all_terms(terms, "search_terms"))
            .order_by("subject__position", "position")
        )
        return [
            SearchResult(
                kind="Concept",
                title=concept.title,
                url=concept.get_absolute_url(),
                context=concept.summary or concept.subject.title,
            )
            for concept in concepts[:MAX_RESULTS_PER_KIND]
        ]

    def _sections(self, terms):
        blocks = (
            ConceptBlock.objects.select_related("concept__subject")
            .filter(self._all_terms(terms, "heading", "plain_text"))
            .order_by("concept__subject__position", "concept__position", "position")
        )
        return [
            SearchResult(
                kind="Section",
                title=f"{block.concept.title}: {block.heading}"
                if block.heading != block.concept.title
                else block.concept.title,
                url=f"{block.concept.get_absolute_url()}#{block.anchor}",
                context=self._excerpt(block.plain_text, terms[0]),
            )
            for block in blocks[:MAX_RESULTS_PER_KIND]
        ]

    def _courses(self, terms):
        courses = Course.objects.select_related(COURSE_JOIN).filter(
            self._all_terms(terms, "name", "code")
        )
        return [
            SearchResult(
                kind="Course",
                title=f"{course.code} {course.name}",
                url=course.get_absolute_url(),
                context=(
                    f"{course.programme.university.short_name} {course.programme.short_name}, "
                    f"semester {course.semester}"
                ),
            )
            for course in courses[:MAX_RESULTS_PER_KIND]
        ]

    def _units(self, terms):
        units = Unit.objects.select_related(f"course__{COURSE_JOIN}").filter(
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

    @staticmethod
    def _excerpt(text: str, term: str) -> str:
        text = " ".join(text.split())
        position = text.lower().find(term.lower())
        if position < 0:
            return text[: EXCERPT_RADIUS * 2]
        start = max(position - EXCERPT_RADIUS, 0)
        excerpt = text[start : position + EXCERPT_RADIUS]
        return f"...{excerpt}..." if start else f"{excerpt}..."
