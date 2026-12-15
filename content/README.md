# Content

Everything the website shows comes from this folder. `manage.py sync_content`
(in `web/`) reads it into the database; a mistake in any file stops the sync
with a message naming the file, and nothing on the site changes.

```
content/
  catalog/
    btech-cse/              one folder per programme; the name is its web address
      programme.yaml        name, number of semesters, specializations
      semester-1.yaml       courses of semester 1 with their units
      ...
      semester-8.yaml
  notes/
    btech-cse/
      semester-3/
        database-management-systems/
          unit-1.md         notes for unit 1 of that course
```

## Catalog

Each programme has its own folder under `catalog/`. Its `programme.yaml` holds:

```yaml
name: B.Tech Computer Science and Engineering
short_name: B.Tech CSE      # used in titles and breadcrumbs
batch: 2023-2027            # optional
semesters: 8                # one semester-<n>.yaml file per semester
position: 1                 # order on the home page
specializations:            # optional
  - {slug: aiml, name: Artificial Intelligence and Machine Learning}
```

To add a programme (for example MCA), create `catalog/mca/` with a
`programme.yaml` and its semester files. Folder names use lowercase letters,
digits and hyphens, and cannot be a name the site already uses (such as
`about`, `search` or `links`).

B.Tech CSE course facts (code, name, credits, weekly hours, unit titles and hours) come from
the UPES B.Tech CSE with Specialization programme handbook, batch 2023-2027.
Only these facts are kept; the handbook's syllabus text is not copied.

A course's web address is built from its name: "Database Management Systems" in
B.Tech CSE semester 3 is `/btech-cse/semester-3/database-management-systems/`. Renaming a course
changes its address and its notes folder.

## Notes

One Markdown file per unit, at
`notes/<programme>/semester-<n>/<course-folder>/unit-<k>.md`.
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
