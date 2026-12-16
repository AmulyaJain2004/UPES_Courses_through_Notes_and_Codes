# Contributing to UPES Courses through Notes and Codes

Thanks for helping. Most contributions are notes for a unit, or fixes to
existing notes.

## Writing notes

1. Find the unit on the website. Its address tells you where the file goes:
   `/btech-cse/semester-3/database-management-systems/unit-2/` is
   `content/notes/btech-cse/semester-3/database-management-systems/unit-2.md`.
2. Write the note in Markdown, with the header described in
   [`content/README.md`](content/README.md). LaTeX maths and code blocks work.
3. List your sources in the header. Notes written with AI help must be read and
   corrected by a person before they are submitted.
4. Open a pull request. Small edits can be made in the GitHub web editor.

## Please don't add

- **Published books, paid material or copied syllabus text.** They are
  copyrighted, and one complaint can take the whole repository down.
- Personal information (phone numbers, roll numbers, marks).
- Raw HTML in notes; it is shown as text.

## License

By contributing you agree that your code is licensed under [MIT](LICENSE) and
your notes under [CC BY-SA 4.0](LICENSE-CONTENT.md).

## Working on the website

The site is the Django project in `web/`. See [`web/README.md`](web/README.md).

```bash
cd web
uv sync
uv run python manage.py migrate
uv run python manage.py sync_content
uv run python manage.py runserver
uv run python manage.py test
```
