from django.urls import path

from apps.library import views

app_name = "library"

SUBJECT_PATH = "<slug:subject_slug>/"
CONCEPT_PATH = f"{SUBJECT_PATH}<slug:concept_slug>/"

# Mounted at /subjects/ in config/urls.py. "collections" is never a concept
# slug (see concept_parser.RESERVED_CONCEPT_SLUGS).
urlpatterns = [
    path("", views.SubjectIndexView.as_view(), name="subjects"),
    path(SUBJECT_PATH, views.SubjectView.as_view(), name="subject"),
    path(
        f"{SUBJECT_PATH}collections/<slug:collection_slug>/",
        views.CollectionView.as_view(),
        name="collection",
    ),
    path(CONCEPT_PATH, views.ConceptView.as_view(), name="concept"),
    path(f"{CONCEPT_PATH}<slug:diagram_name>.svg", views.DiagramView.as_view(), name="diagram"),
]
