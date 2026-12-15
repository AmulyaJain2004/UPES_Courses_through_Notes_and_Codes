from django.views.generic import TemplateView

from apps.search.services.search_service import MAX_QUERY_LENGTH, SearchService


class SearchView(TemplateView):
    template_name = "search/results.html"
    search_service_factory = SearchService

    def get_context_data(self, **kwargs):
        query = self.request.GET.get("q", "").strip()[:MAX_QUERY_LENGTH]
        results = self.search_service_factory().search(query) if query else []
        return super().get_context_data(query=query, results=results, **kwargs)
