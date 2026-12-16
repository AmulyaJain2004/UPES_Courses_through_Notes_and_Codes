"""
Adds universities above programmes (/u/<university>/<programme>/).

The catalog tables are only an index of content/, rebuilt by `sync_content`, so
existing rows are cleared first instead of being guessed into a university.
Run `manage.py sync_content` after migrating.
"""

import django.db.models.deletion
from django.db import migrations, models


def clear_catalog(apps, schema_editor):
    for model_name in ("Unit", "Course", "Specialization", "Programme"):
        apps.get_model("catalog", model_name).objects.all().delete()
    if schema_editor.connection.vendor == "postgresql":
        # PostgreSQL defers foreign key checks to the end of the transaction and
        # refuses to ALTER a table while such checks are pending. Run them now.
        schema_editor.execute("SET CONSTRAINTS ALL IMMEDIATE")


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0002_programmes"),
    ]

    operations = [
        migrations.RunPython(clear_catalog, migrations.RunPython.noop),
        migrations.CreateModel(
            name="University",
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
                ("position", models.PositiveSmallIntegerField()),
            ],
            options={"ordering": ["position", "slug"], "verbose_name_plural": "universities"},
        ),
        migrations.AlterField(model_name="programme", name="slug", field=models.SlugField()),
        migrations.AddField(
            model_name="programme",
            name="university",
            field=models.ForeignKey(
                default=None,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="programmes",
                to="catalog.university",
            ),
            preserve_default=False,
        ),
        migrations.AlterModelOptions(
            name="programme",
            options={"ordering": ["university__position", "position", "slug"]},
        ),
        migrations.AddConstraint(
            model_name="programme",
            constraint=models.UniqueConstraint(
                fields=("university", "slug"), name="unique_programme_per_university"
            ),
        ),
    ]
