# UPES Courses through Notes and Codes

A library of concepts, each explained once, with university courses mapped onto
it unit by unit, starting with UPES B.Tech CSE. Written and shared by students,
for students.

**Website:** [upes-courses-through-notes-and-code.vercel.app](https://upes-courses-through-notes-and-code.vercel.app/)

> **Being rebuilt.** The course catalog for all eight semesters and nine
> specializations is in place, and the concept library that units map onto is
> being written. The old notes were taken out and are still in the git history.

## What's here

| Folder | What it is |
| ------ | ---------- |
| [`content/`](content) | The site's content: concepts (Markdown), sources, resources, collections, the course catalog and overlays (YAML). Start here to write. |
| [`web/`](web) | The website: one Django project rendering plain HTML, no JavaScript. |
| [`client/`](client) | Vercel build: turns `web/` into static pages. |
| [`docs/`](docs) | How content is compiled and how the site is deployed. |
| [`server/`](server) | The old contact-form API, kept running until the new site goes live. |

## How it works

`content/` is the source of truth. `manage.py sync_content` compiles it into a
database, splitting each concept into linkable blocks and rendering Markdown,
LaTeX and diagrams once. See [`docs/CONTENT_ARCHITECTURE.md`](docs/CONTENT_ARCHITECTURE.md). Vercel serves
every page as static HTML; Render runs Django for the contact form and search.
See [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).

## Contributing

Fixes and new notes are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and
[`content/README.md`](content/README.md) for the content format.

## License

- Code: [MIT](LICENSE)
- Original notes: [CC BY-SA 4.0](LICENSE-CONTENT.md)
- Course codes, names and unit titles come from the UPES programme handbook.

This is a student project and is not affiliated with or endorsed by UPES.
