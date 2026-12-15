# UPES Courses through Notes and Codes

> **Under repair.** The site and this repository are being rebuilt from scratch.
> The old notes were taken out for now and are still in the git history. The
> folders and links described below no longer exist until the rebuild lands.

Notes, lab experiments, class code and slides for UPES B.Tech CSE, organised by
year, semester and subject. Written and shared by students, for students.

**Browse it on the website:** [upes-courses-through-notes-and-code.vercel.app](https://upes-courses-through-notes-and-code.vercel.app/)

The website is built from this repository, so anything merged here appears there
automatically.

## What's inside

| Folder | Contents |
| ------ | -------- |
| `1st-year/` | Semesters 1 and 2: C, Python, Linux and Bash, DSA, mathematics, physics, digital electronics |
| `2nd-year/` | Semesters 3 and 4: DBMS, OS, DAA, AI/ML, networks, OOP with Java, plus specializations (AI/ML, Data Science, DevOps, Cloud, Cybersecurity, IoT, Big Data, Full Stack) |
| `3rd-year/` | Semester 5: OOAD, research methodology, automata, cryptography, plus specializations (Deep Learning and more) |
| `ML-DL-Intensive_Training/` | Day-by-day ML and deep learning workshop notebooks and datasets |
| `Important_Resources/` | Official syllabus, reference books, placement prep, GATE, roadmaps |

Each subject folder follows the same layout: a `Study_Kit/` (study notes,
handwritten-notes links, study prompt) shown first on the website, plus
`Notes/`, `Experiments/`, `Class_codes/` and `PYQs/`, shown as the subject's
archive. Every subject page also offers a free AI study prompt. Subjects marked **Needs notes** on the website have
almost nothing yet and are the best place to start contributing.

## Contributing

Notes, lab code and past papers are all welcome. Read the
[contributing guide](CONTRIBUTING.md) for where files go and what not to upload.
In short: fork, add your files to the right folder, open a pull request.

## The website

| Part | Stack | Hosting |
| ---- | ----- | ------- |
| [`client/`](client) | React, TypeScript, Vite, Tailwind | Vercel |
| [`server/`](server) | Django REST Framework (contact form) | Render |

Every pull request runs lint, type checks and tests in GitHub Actions.

## License

- Code: [MIT](LICENSE)
- Original notes: [CC BY-SA 4.0](LICENSE-CONTENT.md)
- Faculty slides, the syllabus and other third-party files belong to their authors; see [LICENSE-CONTENT.md](LICENSE-CONTENT.md#third-party-material).

This is a student project and is not affiliated with or endorsed by UPES.
