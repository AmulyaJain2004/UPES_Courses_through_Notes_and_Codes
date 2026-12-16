"""
The course catalog: programmes, their specializations, courses and units.

These tables are an index of `content/catalog/<programme>/*.yaml`, rebuilt by
`manage.py sync_content`. Edit the YAML, never these rows.
"""

from django.db import models
from django.urls import reverse


def year_of_semester(semester: int) -> int:
    return (semester + 1) // 2


class Programme(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=60)
    batch = models.CharField(max_length=20, blank=True)
    semester_count = models.PositiveSmallIntegerField()
    position = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["position", "slug"]

    def __str__(self):
        return self.short_name

    def get_absolute_url(self):
        return reverse("catalog:programme", kwargs={"programme_slug": self.slug})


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
            kwargs={"programme_slug": self.programme.slug, "specialization_slug": self.slug},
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
        return {
            "programme_slug": self.programme.slug,
            "semester": self.semester,
            "course_slug": self.slug,
        }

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
