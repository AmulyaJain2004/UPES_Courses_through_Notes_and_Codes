# Content

Everything the website shows comes from this folder. `manage.py sync_content`
(in `web/`) compiles it into the database. It reads and checks every file first;
if anything is wrong it lists every problem, naming each file, and nothing on
the site changes.

The library is organised around **concepts**. Each concept (Deadlock, Process,
Semaphore) is explained once, in one place. University courses do not get
their own notes: a course's units are thin maps onto the canonical concepts.

```
content/
  domains/
    computer-science.yaml          a broad area
  subjects/
    operating-systems.yaml         a subject; the file name is its address
  concepts/
    operating-systems/             one folder per subject (its file name above)
      deadlock/                    one folder per concept; the name is its address
        index.md                   the explanation: front matter + Markdown
        wait-for.d2                optional diagram source
        bankers.py                 optional code
  sources/
    operating-systems.yaml         material used to write and check concepts
  resources/
    operating-systems.yaml         links recommended to students
  collections/
    operating-systems/
      fundamentals.yaml            an ordered list of concepts
  catalog/
    upes/                          one folder per university
      university.yaml
      btech-cse/                   one folder per programme
        programme.yaml
        semester-1.yaml ... semester-8.yaml
  overlays/
    upes/
      btech-cse-2023-27/
        operating-systems.yaml     maps a course's units onto concepts
```

Folder and file names use lowercase letters, digits and `-`.

## Domains and subjects

`domains/<domain>.yaml`:

```yaml
title: Computer Science
description: Optional one-line description.
position: 1          # order on the home page
```

`subjects/<subject>.yaml` (the file name is the subject's address,
`/subjects/operating-systems/`):

```yaml
id: os                       # short, stable; concept ids start with it
title: Operating Systems
domain: computer-science
description: Optional.
position: 1
groups:                      # optional sections of the subject page
  - title: Processes
    concepts: [os.process, os.context-switch]
```

Concepts not in any group are listed under "Other concepts". Within the page,
a concept always comes after the concepts it requires.

## Concepts

A concept is something a student could ask about: "Explain X". Its folder is
`concepts/<subject>/<name>/` and its id is `<subject id>.<name>`, for example
`os.deadlock` at `/subjects/operating-systems/deadlock/`. Ids are permanent;
never derive them from a title, and don't rename a concept folder once it is
published (links and search records use the id).

`index.md` starts with front matter, then ordinary Markdown:

```markdown
---
id: os.deadlock
title: Deadlock
subject: os
aliases: [process deadlock, system deadlock]   # optional
requires: [os.process]                         # optional prerequisites
related: [os.starvation]                       # optional
parent: os.resource-allocation                 # optional broader concept
sources: [SRC_OS_001]                          # needed to publish
artifacts:                                     # optional
  - file: wait-for.d2
    title: Wait-for graph
    alt: Two processes, each waiting for a resource the other holds
    caption: A cycle in the wait-for graph means deadlock.
    semantics: >
      P1 holds R1 and waits for R2; P2 holds R2 and waits for R1.
    after: necessary-conditions                # show it after this block
  - file: bankers.py
    title: Banker's algorithm safety check
review:
  status: published            # draft, in-review or published
  reviewed_by: amulya
  reviewed_on: 2026-12-16
---

# Deadlock

:::summary
A deadlock is a set of processes, each waiting for a resource that another
process in the set holds.
:::

## Necessary conditions {#necessary-conditions}

### Mutual exclusion {#mutual-exclusion}

...

:::confusion
## Deadlock vs starvation {#vs-starvation}

...
:::
```

Required: `id`, `title`, `subject`, `review`, and some text. Everything else is
optional: a concept without aliases, examples, diagrams, code or resources still
publishes; `manage.py content_report` measures what is missing instead.

Write Markdown as usual: `##` and `###` headings, lists, tables, fenced code
with a language (```` ```c ````), and LaTeX maths (`$x^2$` inline, `$$ ... $$`
on its own lines). Raw HTML is not allowed and shows as text.

### Blocks and anchors

The site splits every concept into blocks along the structure you write. Each
block can be linked to (`/subjects/operating-systems/deadlock/#mutual-exclusion`)
and is the unit of search and, later, retrieval.

- Text before the first heading is the `overview` block.
- Each `##` and `###` starts a block. A `##` block holds only the text before
  its first `###`.
- Each container (below) is one block.
- Text after a container, under the same heading, is `<anchor>-continued`.

Give every heading a fixed anchor by ending it with `{#anchor}`. Without one the
anchor is made from the heading text, so rewording the heading breaks links;
the content report warns about these. Two places on one page cannot share an
anchor. Anchors starting `diagram-` are kept for diagrams.

A block can cite its own sources: `## Mutual exclusion {#mutual-exclusion src=SRC_OS_002}`.
A `###` block inherits its `##` block's sources; everything else uses the
concept's `sources`.

### Containers

Optional, for content that is a different kind of text:

```markdown
:::summary
One or two sentences. Shown at the top and used in lists and search results.
:::

:::example {#two-printers}
...
:::
```

Types: `summary`, `example`, `intuition`, `confusion`, `warning`. A container
takes its anchor from `{#anchor}` after its name, else from its first heading,
else from its type. Containers cannot be nested.

### Review status

- `draft`: being written. Checked, never shown.
- `in-review`: written, waiting for a human review. Checked, never shown.
- `published`: shown on the site. Needs `sources`, `reviewed_by` and
  `reviewed_on`. AI may help draft, but only a person reviews and publishes.

Published content cannot point at unpublished content: a published concept's
`requires`, `related` and `parent`, collections and overlays may only name
published concepts.

### Artifacts

Files in the concept's folder, listed under `artifacts`:

- **Code** (any extension except `.d2`): shown highlighted. Optional; don't add
  code to concepts that are not about code.
- **Diagrams** (`.d2`, the [D2 language](https://d2lang.com)): rendered to SVG
  when the site is built. A published diagram needs `alt` text. Add a
  `semantics` description of what the diagram shows: search and future
  retrieval read that text, never the picture.

`after: <anchor>` places the artifact after that block; otherwise it goes at
the end. To render diagrams locally, install d2 v0.11.0 and set `D2_BINARY` if
it is not on your PATH (builds use `web/scripts/install_d2.sh`).

## Sources

Material used to write or check content. Citation metadata only; never copy a
source's text.

```yaml
sources:
  - id: SRC_OS_001
    title: "Operating Systems: Three Easy Pieces"
    type: book          # book, documentation, paper, article, standard, course, website
    authors: [Remzi H. Arpaci-Dusseau, Andrea C. Arpaci-Dusseau]
    url: https://pages.cs.wisc.edu/~remzi/OSTEP/
    access: free        # open, free or restricted
    publisher: Arpaci-Dusseau Books   # optional
    year: 2023                        # optional
```

## Resources

Links recommended to students: videos, articles, chapters, simulators. They are
not sources. A resource lists the concepts and/or subjects it helps with; a
concept page also shows its parent concept's resources, and a subject page shows
the subject's resources.

```yaml
resources:
  - id: RES_OS_SYNC_VIDEO
    type: video         # video, article, book, book-chapter, simulator, notes,
                        # documentation, course, tool
    title: Locks and semaphores
    url: https://...
    description: Optional.
    concepts: [os.critical-section, os.semaphore]
    subjects: [os]
```

## Collections

An ordered route through concepts, such as a revision list. Ids only, no prose.
`collections/<subject>/<name>.yaml`, id `<subject id>.<name>`:

```yaml
id: os.synchronization-from-zero
title: Synchronization from Zero
description: Optional.
concepts: [os.process, os.critical-section, os.semaphore]
allow_duplicates: false   # optional
```

## Catalog

Each university has a folder under `catalog/` with a `university.yaml`
(`name`, `short_name`, `position`), and each programme a folder inside it with
`programme.yaml` and one `semester-<n>.yaml` per semester. Addresses follow the
folders: `/u/upes/btech-cse/semester-3/operating-systems/unit-4/`.

B.Tech CSE course facts (code, name, credits, weekly hours, unit titles and
hours) come from the UPES B.Tech CSE with Specialization programme handbook,
batch 2023-2027. Only these facts are kept; the handbook's syllabus text is not
copied. A course's address is made from its name, so renaming a course changes
its address.

## Overlays

An overlay maps one university course onto concepts, unit by unit. It holds ids
only, never explanations: a unit page is an ordered list of links into the
canonical concept pages. `overlays/<university>/<any folder>/<course>.yaml`:

```yaml
id: upes.btech-cse.2023-27.os
university: upes
programme: btech-cse
batch: 2023-2027                  # optional; must match programme.yaml
course:
  code: CSEG2060
  title: Operating Systems        # must match the catalog
  semester: 3
units:
  - number: 2
    title: Process and Thread Management   # optional; must match the catalog
    concepts: [os.process, os.context-switch]
```

## What stops a sync

- malformed YAML or front matter, a missing required field or an unknown one
- a duplicate id (domain, subject, concept, source, resource, collection, overlay)
- a concept folder that doesn't match its id, or a subject that doesn't exist
- a prerequisite, related or parent concept that doesn't exist, or a cycle of
  prerequisites
- a published concept with no source, no reviewer, or pointing at unpublished content
- a source id that is not defined in `sources/`
- two places on one page with the same anchor
- a missing artifact file, a published diagram without `alt`, a diagram d2 can't render
- a collection or overlay naming a missing or unpublished concept, or a unit or
  course not in the catalog

Warnings never stop a sync. Run `uv run python manage.py content_report` in
`web/` to see them with per-subject metrics: missing aliases, examples,
diagrams, resources or summaries, large blocks, headings without a fixed anchor,
isolated concepts and unused sources.
