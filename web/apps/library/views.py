"""HTTP layer only: ask a selector for data, 404 when there is none, render."""

from django.http import Http404, HttpResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csp import csp_override
from django.views.generic import TemplateView

from apps.catalog.selectors import curricula_for_concept
from apps.core.caching import cached_page
from apps.library import selectors

# A diagram is a standalone SVG document. D2 styles it with an inline <style>
# element, which the site-wide policy would block; scripts stay forbidden.
DIAGRAM_CSP = {
    "default-src": ["'none'"],
    "style-src": ["'unsafe-inline'"],
    "img-src": ["data:"],
    "font-src": ["data:"],
}


@cached_page
class SubjectIndexView(TemplateView):
    template_name = "library/subject_index.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(domains=selectors.domains_with_subjects(), **kwargs)


@cached_page
class SubjectView(TemplateView):
    template_name = "library/subject.html"

    def get_context_data(self, **kwargs):
        subject_map = selectors.subject_map(self.kwargs["subject_slug"])
        if subject_map is None:
            raise Http404("No such subject")
        return super().get_context_data(
            subject_map=subject_map, subject=subject_map.subject, **kwargs
        )


@cached_page
class ConceptView(TemplateView):
    template_name = "library/concept.html"

    def get_context_data(self, **kwargs):
        page = selectors.concept_page(self.kwargs["subject_slug"], self.kwargs["concept_slug"])
        if page is None:
            raise Http404("No such concept")
        return super().get_context_data(
            page=page,
            concept=page.concept,
            subject=page.concept.subject,
            curricula=curricula_for_concept(page.concept.id),
            **kwargs,
        )


@cached_page
class CollectionView(TemplateView):
    template_name = "library/collection.html"

    def get_context_data(self, **kwargs):
        collection = selectors.collection_with_concepts(
            self.kwargs["subject_slug"], self.kwargs["collection_slug"]
        )
        if collection is None:
            raise Http404("No such collection")
        return super().get_context_data(
            collection=collection,
            subject=collection.subject,
            concepts=[entry.concept for entry in collection.entries.all()],
            **kwargs,
        )


@cached_page
@method_decorator(csp_override(DIAGRAM_CSP), name="dispatch")
class DiagramView(View):
    def get(self, request, subject_slug, concept_slug, diagram_name):
        artifact = selectors.diagram(subject_slug, concept_slug, diagram_name)
        if artifact is None:
            raise Http404("No such diagram")
        return HttpResponse(artifact.rendered, content_type="image/svg+xml; charset=utf-8")
