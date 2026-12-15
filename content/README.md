# Content

Everything the website shows comes from this folder. `manage.py sync_content`
(in `web/`) reads it into the database; a mistake in any file stops the sync
with a message naming the file, and nothing on the site changes.

```
content/
  catalog/
    programme.yaml        programme and specializations
    semester-1.yaml       courses of semester 1 with their units
    ...
    semester-8.yaml
  notes/
    semester-3/
      database-management-systems/
        unit-1.md         notes for unit 1 of that course
```

## Catalog

Course facts (code, name, credits, weekly hours, unit titles and hours) come from
the UPES B.Tech CSE with Specialization programme handbook, batch 2023-2027.
Only these facts are kept; the handbook's syllabus text is not copied.

A course's web address is built from its name: "Database Management Systems" in
semester 3 is `/semester-3/database-management-systems/`. Renaming a course
changes its address and its notes folder.

## Notes

One Markdown file per unit, at `notes/semester-<n>/<course-folder>/unit-<k>.md`.
The course folder is the last part of the course's web address. Start every file
with a header:

```markdown
---
authors: [Your Name]
sources: ["Faculty slides, unit 3", "Own class notes"]
updated: 2026-12-15
draft: false
---
## First topic

Text, lists, tables, code blocks and maths.
```

- `title` is optional; the unit title from the catalog is used otherwise.
- `draft: true` keeps a note off the site.
- Use `##` for topics and `###` for subtopics; they become the unit's contents list.
- Maths is LaTeX: `$x^2$` inline, `$$ ... $$` on its own lines. It becomes
  MathML, which prints correctly to PDF.
- Code blocks name their language (```` ```sql ````) to get highlighting.
- Raw HTML is not allowed and is shown as text.
