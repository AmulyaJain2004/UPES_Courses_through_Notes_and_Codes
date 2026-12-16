"""
The compiled knowledge library: domains, subjects, concepts and their blocks,
sources, resources, artifacts and collections.

Every row is rebuilt from `content/` by `manage.py sync_content`; edit the
files, never these rows. Ids are the stable string ids written in the content
(`os.deadlock`, `os.deadlock#mutual-exclusion`, `SRC_OS_001`), so links and a
future retrieval index can rely on them across rebuilds. Only published
concepts are stored.
"""

from django.db import models
from django.urls import reverse

from apps.library.ir import ArtifactKind, BlockType, EdgeKind

ID_LENGTH = 120


def choices_of(enum) -> list[tuple[str, str]]:
    return [(member.value, member.value) for member in enum]


class Domain(models.Model):
    id = models.CharField(primary_key=True, max_length=ID_LENGTH)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    position = models.IntegerField()

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return self.title


class Subject(models.Model):
    id = models.CharField(primary_key=True, max_length=ID_LENGTH)
    slug = models.SlugField(unique=True, max_length=ID_LENGTH)
    domain = models.ForeignKey(Domain, on_delete=models.CASCADE, related_name="subjects")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    position = models.IntegerField()
    # [{"title": ..., "concept_ids": [...]}, ...] in display order.
    groups = models.JSONField(default=list)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("library:subject", kwargs={"subject_slug": self.slug})


class Source(models.Model):
    """Material used to write or verify content. Citation metadata only."""

    id = models.CharField(primary_key=True, max_length=ID_LENGTH)
    title = models.CharField(max_length=300)
    kind = models.CharField(max_length=20)
    authors = models.JSONField(default=list)
    url = models.URLField(blank=True, max_length=500)
    access = models.CharField(max_length=20, blank=True)
    publisher = models.CharField(max_length=200, blank=True)
    year = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title


class Concept(models.Model):
    id = models.CharField(primary_key=True, max_length=ID_LENGTH)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="concepts")
    slug = models.SlugField(max_length=ID_LENGTH)
    title = models.CharField(max_length=200)
    aliases = models.JSONField(default=list)
    summary = models.TextField(blank=True)
    # Title, aliases and subject title on one line, for site search.
    search_terms = models.TextField(blank=True)
    parent = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True, related_name="children"
    )
    sources = models.ManyToManyField(Source, related_name="concepts", blank=True)
    reviewed_by = models.CharField(max_length=100)
    reviewed_on = models.DateField()
    source_path = models.CharField(max_length=300)
    # Order on the subject page: every prerequisite comes first.
    position = models.PositiveIntegerField()

    class Meta:
        ordering = ["subject_id", "position"]
        constraints = [
            models.UniqueConstraint(fields=["subject", "slug"], name="unique_concept_per_subject")
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse(
            "library:concept",
            kwargs={"subject_slug": self.subject.slug, "concept_slug": self.slug},
        )


class ConceptBlock(models.Model):
    """A semantic block: the unit of deep links, search hits and retrieval."""

    id = models.CharField(primary_key=True, max_length=ID_LENGTH * 2)
    concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name="blocks")
    anchor = models.CharField(max_length=ID_LENGTH)
    block_type = models.CharField(max_length=12, choices=choices_of(BlockType))
    heading = models.CharField(max_length=300)
    heading_path = models.JSONField(default=list)
    plain_text = models.TextField(blank=True)
    html = models.TextField()
    source_ids = models.JSONField(default=list)
    content_hash = models.CharField(max_length=64)
    position = models.PositiveIntegerField()
    # 2 or 3 when the heading belongs in the page's contents, else 0.
    toc_level = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["concept_id", "position"]
        constraints = [
            models.UniqueConstraint(fields=["concept", "anchor"], name="unique_block_anchor"),
            models.UniqueConstraint(fields=["concept", "position"], name="unique_block_position"),
        ]

    def __str__(self):
        return self.id

    @property
    def section(self) -> str:
        return " > ".join(self.heading_path)


class ConceptEdge(models.Model):
    from_concept = models.ForeignKey(
        Concept, on_delete=models.CASCADE, related_name="outgoing_edges"
    )
    to_concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name="incoming_edges")
    kind = models.CharField(max_length=10, choices=choices_of(EdgeKind))
    position = models.PositiveIntegerField()

    class Meta:
        ordering = ["from_concept_id", "kind", "position"]
        constraints = [
            models.UniqueConstraint(
                fields=["from_concept", "to_concept", "kind"], name="unique_concept_edge"
            )
        ]

    def __str__(self):
        return f"{self.from_concept_id} {self.kind} {self.to_concept_id}"


class Artifact(models.Model):
    id = models.CharField(primary_key=True, max_length=ID_LENGTH * 2)
    concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name="artifacts")
    kind = models.CharField(max_length=10, choices=choices_of(ArtifactKind))
    file_name = models.CharField(max_length=120)
    name = models.SlugField(max_length=120)
    title = models.CharField(max_length=200)
    caption = models.TextField(blank=True)
    alt = models.TextField(blank=True)
    semantics = models.TextField(blank=True)
    language = models.CharField(max_length=40, blank=True)
    after_anchor = models.CharField(max_length=ID_LENGTH, blank=True)
    source_text = models.TextField()
    # Highlighted HTML for code; the SVG document for diagrams.
    rendered = models.TextField()
    position = models.PositiveIntegerField()

    class Meta:
        ordering = ["concept_id", "position"]

    def __str__(self):
        return self.id

    def get_absolute_url(self):
        """Diagrams are served as their own SVG files."""
        return reverse(
            "library:diagram",
            kwargs={
                "subject_slug": self.concept.subject.slug,
                "concept_slug": self.concept.slug,
                "diagram_name": self.name,
            },
        )

    @property
    def is_diagram(self) -> bool:
        return self.kind == ArtifactKind.DIAGRAM


class Resource(models.Model):
    """An external link recommended to students. Not a source."""

    id = models.CharField(primary_key=True, max_length=ID_LENGTH)
    kind = models.CharField(max_length=20)
    title = models.CharField(max_length=300)
    url = models.URLField(max_length=500)
    description = models.TextField(blank=True)
    concepts = models.ManyToManyField(Concept, related_name="resources", blank=True)
    subjects = models.ManyToManyField(Subject, related_name="resources", blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title


class Collection(models.Model):
    """An ordered list of concepts, such as a revision route. Holds no prose."""

    id = models.CharField(primary_key=True, max_length=ID_LENGTH)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="collections")
    slug = models.SlugField(max_length=ID_LENGTH)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["subject_id", "title"]
        constraints = [
            models.UniqueConstraint(
                fields=["subject", "slug"], name="unique_collection_per_subject"
            )
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse(
            "library:collection",
            kwargs={"subject_slug": self.subject.slug, "collection_slug": self.slug},
        )


class CollectionConcept(models.Model):
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name="entries")
    concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name="+")
    position = models.PositiveIntegerField()

    class Meta:
        ordering = ["collection_id", "position"]
        constraints = [
            models.UniqueConstraint(
                fields=["collection", "position"], name="unique_collection_position"
            )
        ]

    def __str__(self):
        return f"{self.collection_id} {self.position}: {self.concept_id}"
