# UPES Courses through Notes and Codes

Course notes for UPES B.Tech CSE, organised by semester, course and unit.
Written and shared by students, for students.

**Website:** [upes-courses-through-notes-and-code.vercel.app](https://upes-courses-through-notes-and-code.vercel.app/)

> **Being rebuilt.** The course catalog for all eight semesters and nine
> specializations is in place; unit notes are being written. The old notes were
> taken out and are still in the git history.

## What's here

| Folder | What it is |
| ------ | ---------- |
| [`content/`](content) | The site's content: the course catalog (YAML) and unit notes (Markdown). Start here to write notes. |
| [`web/`](web) | The website: one Django project rendering plain HTML, no JavaScript. |
| [`client/`](client) | Vercel build: turns `web/` into static pages. |
| [`docs/`](docs) | How the site is deployed. |
| [`server/`](server) | The old contact-form API, kept running until the new site goes live. |

## How it works

`content/` is the source of truth. `manage.py sync_content` loads it into a
database, rendering Markdown and LaTeX to HTML and MathML once. Vercel serves
every page as static HTML; Render runs Django for the contact form and search.
See [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).

## Contributing

Fixes and new notes are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and
[`content/README.md`](content/README.md) for the note format.

## License

- Code: [MIT](LICENSE)
- Original notes: [CC BY-SA 4.0](LICENSE-CONTENT.md)
- Course codes, names and unit titles come from the UPES programme handbook.

This is a student project and is not affiliated with or endorsed by UPES.
