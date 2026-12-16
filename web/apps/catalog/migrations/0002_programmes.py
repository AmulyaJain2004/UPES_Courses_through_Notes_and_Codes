"""
Adds programmes above semesters.

The catalog tables are only an index of content/, rebuilt by `sync_content`, so
existing rows are cleared first instead of being guessed into a programme.
Run `manage.py sync_content` after migrating.
"""

import django.db.models.deletion
from django.db import migrations, models


def clear_catalog(apps, schema_editor):
    for model_name in ("Unit", "Course", "Specialization"):
        apps.get_model("catalog", model_name).objects.all().delete()
    if schema_editor.connection.vendor == "postgresql":
        # PostgreSQL defers foreign key checks to the end of the transaction and
        # refuses to ALTER a table while such checks are pending. Run them now.
        schema_editor.execute("SET CONSTRAINTS ALL IMMEDIATE")


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(clear_catalog, migrations.RunPython.noop),
        migrations.CreateModel(
            name="Programme",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("slug", models.SlugField(unique=True)),
                ("name", models.CharField(max_length=200)),
                ("short_name", models.CharField(max_length=60)),
                ("batch", models.CharField(blank=True, max_length=20)),
                ("semester_count", models.PositiveSmallIntegerField()),
                ("position", models.PositiveSmallIntegerField()),
            ],
            options={"ordering": ["position", "slug"]},
        ),
        migrations.RemoveConstraint(model_name="course", name="unique_course_per_semester"),
        migrations.AlterField(
            model_name="specialization", name="slug", field=models.SlugField()
        ),
        migrations.AddField(
            model_name="specialization",
            name="programme",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="specializations",
                to="catalog.programme",
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="course",
            name="programme",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="courses",
                to="catalog.programme",
            ),
            preserve_default=False,
        ),
        migrations.AlterModelOptions(
            name="specialization", options={"ordering": ["programme__position", "position"]}
        ),
        migrations.AlterModelOptions(
            name="course", options={"ordering": ["programme__position", "semester", "position"]}
        ),
        migrations.AddConstraint(
            model_name="specialization",
            constraint=models.UniqueConstraint(
                fields=("programme", "slug"), name="unique_specialization_per_programme"
            ),
        ),
        migrations.AddConstraint(
            model_name="course",
            constraint=models.UniqueConstraint(
                fields=("programme", "semester", "slug"), name="unique_course_per_semester"
            ),
        ),
    ]
