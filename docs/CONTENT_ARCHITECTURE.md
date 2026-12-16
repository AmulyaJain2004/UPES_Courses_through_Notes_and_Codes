# Content architecture

The site is a general knowledge library. The canonical object is a **concept**,
explained once. University syllabi are thin **overlays** that route through
those concepts. Authoring rules are in [`content/README.md`](../content/README.md);
this document explains how content becomes pages and, later, retrieval data.

```
content/ (git: YAML + Markdown + D2)          the only source of truth
   |  loaders: parse each file, report every problem
   v
Knowledge IR (web/apps/library/ir.py)          frozen dataclasses
   |  validators: references, cycles, review rules (errors); quality (warnings)
   v
+------------------+--------------------+------------------------+
| database         | static site        | retrieval records      |
| sync_content,    | build_static_site  | export_retrieval_      |
| one transaction  | (Vercel)           | records (JSON lines)   |
+------------------+--------------------+------------------------+
```

Nothing downstream of the IR parses Markdown. The database is a compiled copy,
rebuilt in full on every sync; edit files, never rows.

## Primitives

| Primitive  | Lives in                              | Key                         |
|------------|---------------------------------------|-----------------------------|
| Domain     | `domains/<id>.yaml`                   | `computer-science`          |
| Subject    | `subjects/<slug>.yaml`                | `os` (slug `operating-systems`) |
| Concept    | `concepts/<subject>/<name>/index.md`  | `os.deadlock`               |
| Block      | derived from a concept's structure    | `os.deadlock#mutual-exclusion` |
| Source     | `sources/*.yaml` (provenance)         | `SRC_OS_001`                |
| Resource   | `resources/*.yaml` (recommendations)  | `RES_OS_SYNC_VIDEO`         |
| Artifact   | files next to `index.md` (code, D2)   | `os.deadlock/bankers.py`    |
| Collection | `collections/<subject>/<name>.yaml`   | `os.fundamentals`           |
| Overlay    | `overlays/<university>/.../*.yaml`    | `upes.btech-cse.2023-27.os` |

Relationships: `requires` (validated acyclic; orders subject pages) and
`related`, stored as `ConceptEdge` rows for later traversal; `parent` for a
broader concept.

## Compiler (web/)

- `apps/library/services/markdown_renderer.py`: markdown-it with raw HTML off,
  LaTeX to MathML, Pygments, `{#anchor src=...}` on headings, `:::` containers.
- `apps/library/services/block_parser.py`: splits tokens into `BlockIR`s along
  headings and containers. No token-count chunking, no overlap.
- `apps/library/services/concept_parser.py`: front matter, review rules,
  artifacts (D2 rendered by `diagram_renderer.py`).
- `apps/library/services/library_loader.py`: walks `content/` into a `LibraryIR`.
- `apps/library/services/library_validator.py`: cross-file errors and warnings.
- `apps/catalog/services/overlays.py`: overlay loading, validation and sync.
- `apps/content/services/content_pipeline.py`: `load()` (files to validated IR)
  and `sync()` (one transaction for catalog, library and overlays).

## Runtime

- `/subjects/<subject>/` subject map; `/subjects/<subject>/<concept>/` concept
  page assembled from its blocks; `/subjects/<subject>/collections/<name>/`.
- `/u/<university>/<programme>/semester-<n>/<course>/unit-<k>/` unit routes.
  Old `/semester-*`, `/specializations/*` and `/btech-cse/*` addresses 301 here
  (Django and `client/vercel.json`).
- Search (`apps/search`) is deterministic keyword matching over concepts
  (title, aliases, subject), blocks (heading, text), courses and units.
- Every public page is in a sitemap, so it is also in the static export.

## Retrieval readiness (no AI yet)

`manage.py export_retrieval_records` writes one record per published block with
text (plus one per diagram `semantics`):

```json
{"id": "os.deadlock#mutual-exclusion", "subject": "os", "concept": "os.deadlock",
 "concept_title": "Deadlock", "section": "Necessary conditions > Mutual exclusion",
 "type": "core", "aliases": ["process deadlock"], "requires": ["os.process"],
 "text": "...", "url": "/subjects/operating-systems/deadlock/#mutual-exclusion",
 "source_ids": ["SRC_OS_001"], "content_hash": "..."}
```

`content_hash` (`apps/library/services/content_hash.py`) covers normalised text
plus concept, section, type and sources. A future embedding index re-embeds a
record only when its hash changes or the embedding model version changes;
`HASH_VERSION` forces a full rebuild when the rule itself changes.

A future retrieval layer should consume these records (or the IR) and add, in
order: lexical search evaluation, then embeddings, then prerequisite traversal
over `ConceptEdge`, then context assembly with citations that deep-link to block
anchors. Only reviewed, published content enters the index.

## Not here, on purpose

No LLM calls, embeddings, vector or graph databases, agent frameworks, uploads,
OCR or accounts. Structure that can be written down once is written down once
(ids, anchors, prerequisites, sources) instead of being inferred by a model.
