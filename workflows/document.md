---
name: document
description: Write or update the project documentation in documentation/ — a feature, an external service, an architecture pattern or the whole tree
arguments: <feature | external service | module | .>
trigger: Use when the user asks to document a feature, an external service integration, an architecture pattern or a whole project in the documentation folder, or to refresh an existing page of it. Not for inline code comments.
requires: none
---

# Document

Write or update a page of the project's `documentation/` folder, so a developer or an agent joining the
project understands what the code alone does not tell: business rules, sources of truth, invariants,
external configuration and how to operate it. Never add doc comments to the code: the team does not
document inline.

## Where it goes

Every Hexium project keeps its documentation in `documentation/` at the repository root, with
`documentation/index.md` as the entry point. When the folder exists, follow its layout as it is, even
where it differs from the default below: consistency within a project beats consistency across
projects. When it does not exist, start from this tree and create only what the target needs:

```
documentation/
├── index.md                  # table of contents, one line of description per link
├── getting-started.md        # install and first run
├── configuration.md          # .env keys and config files that matter
├── running-services.md       # queues, scheduler, websockets, anything `sail up` does not start
├── useful-commands.md
├── known-issues.md
├── features/                 # one page per business feature, subfolder when a feature has several
├── architecture/             # cross-cutting patterns (caching, authorization, multi-tenancy)
├── external-services/        # one page per integrated service, plus an index.md
├── guidelines/               # code style and git rules specific to the project
└── assets/img/               # screenshots and diagrams referenced by the pages
```

`external-services/index.md` links the dedicated pages and lists the remaining services in a table
(service, usage, configuration key), so every integration is findable even without its own page.

## What a page contains

- What the feature or service is for, in two or three sentences, then the rules that matter: sources
  of truth, invariants, edge cases, what must never be done and why.
- The entry points by name (classes, actions, routes, jobs, config keys), so the reader can jump into
  the code. Endpoints as a table (route, name, description) when there are several.
- For an external service: the `.env` keys and their meaning per environment, where the credentials
  live (password manager entry name, never the secret), webhooks, operations and troubleshooting.
- Flows and topologies as ASCII diagrams when they are clearer than prose.
- A table of contents at the top when the page has more than four sections.

Do not paraphrase the code line by line: what a reader can get from one file does not belong in the
documentation. Every claim must be checked against the code; when something cannot be verified (a
production setting, a business reason), ask instead of guessing.

## Done

- The page is written in English, wrapped at 120 characters, and linked from `documentation/index.md`
  (or from the index of its folder) with a one-line description.
- An existing page is updated in place: outdated statements are corrected, not appended below.
- Report the files created or changed. When the page documents a pattern that must be read before
  touching some code, suggest a line pointing to it in the project's `CLAUDE.md`; do not add it.
