"""
University curricula: universities, programmes, specializations, courses, units,
and overlays that map each unit onto canonical library concepts.

These tables are an index of `content/catalog/` and `content/overlays/`, rebuilt
by `manage.py sync_content`. Edit the YAML, never these rows. A university unit
holds no prose of its own: its overlay is an ordered route through concepts.
"""

from django.db import models
from django.urls import reverse


def year_of_semester(semester: int) -> int:
    return (semester + 1) // 2


class University(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=60)
    position = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["position", "slug"]
        verbose_name_plural = "universities"

    def __str__(self):
        return self.short_name

    def get_absolute_url(self):
        return reverse("catalog:university", kwargs={"university_slug": self.slug})


class Programme(models.Model):
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name="programmes")
    slug = models.SlugField()
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=60)
    batch = models.CharField(max_length=20, blank=True)
    semester_count = models.PositiveSmallIntegerField()
    position = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["university__position", "position", "slug"]
        constraints = [
            models.UniqueConstraint(
                fields=["university", "slug"], name="unique_programme_per_university"
            )
        ]

    def __str__(self):
        return self.short_name

    def get_absolute_url(self):
        return reverse("catalog:programme", kwargs=self.url_kwargs())

    def url_kwargs(self) -> dict:
        return {"university_slug": self.university.slug, "programme_slug": self.slug}


class Specialization(models.Model):
    programme = models.ForeignKey(
        Programme, on_delete=models.CASCADE, related_name="specializations"
    )
    slug = models.SlugField()
    name = models.CharField(max_length=120)
    position = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["programme__position", "position"]
        constraints = [
            models.UniqueConstraint(
                fields=["programme", "slug"], name="unique_specialization_per_programme"
            )
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse(
            "catalog:specialization",
            kwargs={**self.programme.url_kwargs(), "specialization_slug": self.slug},
        )


class Course(models.Model):
    class Kind(models.TextChoices):
        THEORY = "theory", "Theory"
        LAB = "lab", "Lab"
        PROJECT = "project", "Project"
        LIFE_SKILLS = "life-skills", "Life skills"

    programme = models.ForeignKey(Programme, on_delete=models.CASCADE, related_name="courses")
    semester = models.PositiveSmallIntegerField()
    slug = models.SlugField(max_length=120)
    # Not unique: the handbook reuses a few codes across courses.
    code = models.CharField(max_length=12)
    name = models.CharField(max_length=200)
    kind = models.CharField(max_length=12, choices=Kind.choices)
    credits = models.PositiveSmallIntegerField()
    lecture_hours = models.PositiveSmallIntegerField()
    tutorial_hours = models.PositiveSmallIntegerField()
    practical_hours = models.PositiveSmallIntegerField()
    specializations = models.ManyToManyField(Specialization, related_name="courses", blank=True)
    position = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["programme__position", "semester", "position"]
        constraints = [
            models.UniqueConstraint(
                fields=["programme", "semester", "slug"], name="unique_course_per_semester"
            )
        ]

    def __str__(self):
        return f"{self.code} {self.name}"

    def get_absolute_url(self):
        return reverse("catalog:course", kwargs=self.url_kwargs())

    def url_kwargs(self) -> dict:
        return {**self.programme.url_kwargs(), "semester": self.semester, "course_slug": self.slug}

    @property
    def year(self) -> int:
        return year_of_semester(self.semester)


class Unit(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="units")
    number = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=200)
    hours = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["number"]
        constraints = [
            models.UniqueConstraint(fields=["course", "number"], name="unique_unit_per_course")
        ]

    def __str__(self):
        return f"Unit {self.number}: {self.title}"

    def get_absolute_url(self):
        return reverse(
            "catalog:unit", kwargs={**self.course.url_kwargs(), "unit_number": self.number}
        )


class Overlay(models.Model):
    """Maps one university course onto canonical concepts, unit by unit."""

    id = models.CharField(primary_key=True, max_length=120)
    course = models.OneToOneField(Course, on_delete=models.CASCADE, related_name="overlay")
    source_path = models.CharField(max_length=300)

    def __str__(self):
        return self.id


class OverlayConcept(models.Model):
    """One step of a unit's route: a link to a canonical concept, never a copy."""

    overlay = models.ForeignKey(Overlay, on_delete=models.CASCADE, related_name="entries")
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name="overlay_concepts")
    concept = models.ForeignKey(
        "library.Concept", on_delete=models.CASCADE, related_name="overlay_entries"
    )
    position = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["unit_id", "position"]
        constraints = [
            models.UniqueConstraint(fields=["unit", "position"], name="unique_overlay_position"),
            models.UniqueConstraint(fields=["unit", "concept"], name="unique_overlay_concept"),
        ]

    def __str__(self):
        return f"{self.unit} {self.position}: {self.concept_id}"
