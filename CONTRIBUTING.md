# Contributing to UPES Courses through Notes and Codes

Thanks for helping the next batch! Notes, lab code, class code and past papers
(PYQs) are all welcome. Anything you add here appears on the website
automatically after it is merged.

## Where files go

```
<year>/Semester-<n>/<Subject_Name>/
├── Notes/         # your notes: Markdown, PDF, handwritten scans
├── Experiments/   # lab work, one folder per experiment (Experiment-1, Experiment-2, …)
├── Class_codes/   # code written in class
└── PYQs/          # previous year question papers
```

Specialization subjects live in `Semester-<n>-Specializations/`. The website
turns folder names into titles (`Data_Science` → "Data Science"), so use
underscores or hyphens instead of spaces.

Check [`Important_Resources/Syllabus`](Important_Resources/Syllabus) to see
which units and experiments a subject has. Subjects marked **Needs notes** on
the website have almost nothing yet and are the best place to start.

## How to contribute

1. **Fork** this repository on GitHub.
2. **Add your files** in the right folder. Small fixes can be made directly in
   the GitHub web editor ("Add file" → "Upload files").
3. **Open a pull request** describing what you added.

## Please don't upload

- **Published books or paid material.** They are copyrighted, and one complaint
  can take the whole repository down. Add the title to
  [`Important_Resources/Reference_Books`](Important_Resources/Reference_Books) instead.
- Personal information (phone numbers, roll numbers, marks).
- Empty placeholder files. A folder can wait until it has real content.
- Very large files (over 25 MB). Link to them instead.

## License

By contributing you agree that your code is licensed under [MIT](LICENSE) and
your notes under [CC BY-SA 4.0](LICENSE-CONTENT.md).

## Working on the website

The site lives in `client/` (React + TypeScript + Vite) and `server/` (Django,
contact form only). See [`server/README.md`](server/README.md) for the backend.

```bash
cd client
npm install
npm run dev      # generates the content index from the repository, then starts Vite
npm test         # unit tests
npm run lint && npm run typecheck
```
