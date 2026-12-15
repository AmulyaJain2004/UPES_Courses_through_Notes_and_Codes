"""
Unit notes, rendered from `content/notes/**/unit-<n>.md` by `manage.py sync_content`.

HTML is rendered once at sync time and stored, so serving a note is a lookup.
`plain_text` is the same note as text, for search and (later) RAG chunking.
"""

from django.db import models

from apps.catalog.models import Unit


class Note(models.Model):
    unit = models.OneToOneField(Unit, on_delete=models.CASCADE, related_name="note")
    title = models.CharField(max_length=200)
    body_html = models.TextField()
    plain_text = models.TextField()
    table_of_contents = models.JSONField(default=list)
    authors = models.JSONField(default=list)
    sources = models.JSONField(default=list)
    updated_on = models.DateField(null=True, blank=True)
    source_path = models.CharField(max_length=300)

    def __str__(self):
        return self.title
