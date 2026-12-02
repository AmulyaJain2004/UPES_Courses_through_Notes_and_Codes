# Contributing to UPES Courses through Notes and Codes

Thanks for helping the next batch! Notes, lab code, class code and past papers
(PYQs) are all welcome. Anything you add here appears on the website
automatically after it is merged.

## Where files go

```
<year>/Semester-<n>/<Subject_Name>/
├── Study_Kit/     # curated material, shown first on the subject page
│   ├── notes.md          # unit-wise study notes (AI-generated is fine, see below)
│   ├── links.md          # links to good handwritten notes elsewhere
│   └── study-prompt.md   # optional: replaces the auto-generated study prompt
├── Notes/         # your notes: Markdown, PDF, handwritten scans
├── Experiments/   # lab work, one folder per experiment (Experiment-1, Experiment-2, …)
├── Class_codes/   # code written in class
└── PYQs/          # previous year question papers
```

On the website, each subject page shows its **Study kit** first and everything
else under **Archive**.

Specialization subjects live in `Semester-<n>-Specializations/`. The website
turns folder names into titles (`Data_Science` → "Data Science"), so use
underscores or hyphens instead of spaces.

Check [`Important_Resources/Syllabus`](Important_Resources/Syllabus) to see
which units and experiments a subject has. Subjects marked **Needs notes** on
the website have almost nothing yet and are the best place to start.

## Study kits

Every subject page already offers a **study prompt**, generated from the
subject's name and semester: anyone can paste it into ChatGPT, Claude or Gemini
to get a tutor for that subject. A study kit adds two files on top of that.

**`Study_Kit/notes.md`: study notes.** Generate them with the
[notes-writing prompt](Important_Resources/Study_Kit_Templates/notes-writing-prompt.md),
paste in the subject's syllabus units, then read the result before submitting.
Start the file with the template's header saying the notes are AI-generated and
who reviewed them. Fix anything that is wrong; unreviewed AI notes erode trust
in the whole site.

**`Study_Kit/links.md`: handwritten notes.** Link to notes that are already
public (a senior's Drive folder shared with permission, a site that offers
them). **Link, don't upload**: copies of other people's notes or books can get
the repository taken down. Use the
[links template](Important_Resources/Study_Kit_Templates/links-template.md).

**`Study_Kit/study-prompt.md`: optional.** Only if you have a better prompt
than the generated one for this subject.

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
